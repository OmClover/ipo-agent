import json
import re
from datetime import date

from langchain_core.messages import HumanMessage, SystemMessage

from app.models.ipo import IPO
from app.services.llm import get_llm
from app.services.scoring_service import calculate_ipo_score
from app.tools.web_search import search_web


DISCOVERY_QUERIES = [
    "India IPO currently open today active IPO issue dates price band NSE BSE",
    "India SME IPO currently open subscription closing date price band",
    "NSE BSE public issues IPO open issue current week India",
]


def content_to_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            parts.append(str(item.get("text", "")) if isinstance(item, dict) else str(item))
        return "\n".join(parts)
    return str(content)


def extract_json(text: str) -> dict:
    text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text.strip(), flags=re.I)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("Model response did not contain a JSON object.")
    return json.loads(text[start:end + 1])


def discovery_node(state: dict) -> dict:
    search_results = []
    for query in DISCOVERY_QUERIES:
        search_results.append({"query": query, "result": search_web(query)})

    prompt = f"""
Today's date is {date.today().isoformat()}.
Identify Indian IPOs that appear CURRENTLY OPEN for subscription today.
Use only supplied search results. Exclude upcoming, closed, listed, withdrawn
or expired issues. If open status cannot be verified, exclude it and explain
why in uncertain_items.

Return JSON only:
{{
 "ipos": [{{
  "company_name":"string","symbol":null,"ipo_type":"Mainboard or SME or null",
  "exchange":"NSE/BSE/unknown","price_band_low":null,"price_band_high":null,
  "issue_size_crore":null,"opening_date":null,"closing_date":null,
  "listing_date":null,"fresh_issue_crore":null,"offer_for_sale_crore":null,
  "lot_size":null,"drhp_url":null,"rhp_url":null,"status":"Open",
  "source_urls":["full URL"],"source_notes":"evidence status is open today"
 }}],
 "uncertain_items":["issue and reason"]
}}
Use null for unknown values. Do not guess. Every listed IPO must have a
source URL and evidence its subscription window includes today's date.

Search results:
{json.dumps(search_results, ensure_ascii=False, default=str)[:45000]}
"""
    response = get_llm().invoke([
        SystemMessage(content="You are a careful Indian primary-market data analyst. Never fabricate facts."),
        HumanMessage(content=prompt),
    ])
    data = extract_json(content_to_text(response.content))

    unique = {}
    for raw in data.get("ipos", []):
        try:
            ipo = IPO(**raw)
            key = (ipo.company_name.strip().lower(), ipo.closing_date or "")
            unique[key] = ipo.model_dump()
        except Exception:
            continue

    return {
        "ipos": list(unique.values()),
        "uncertain_items": data.get("uncertain_items", []),
        "discovery_searches": len(DISCOVERY_QUERIES),
    }


def analyse_one_ipo(ipo: dict) -> dict:
    prompt = f"""
Analyse this Indian IPO only from supplied information and linked source data.
Do not invent financial numbers. Missing values must remain null and must be
listed in data_gaps.

Return JSON only:
{{
 "category_scores": {{
  "growth":null,"profitability":null,"debt_health":null,"returns":null,
  "valuation":null,"cash_flow":null,"management":null
 }},
 "positives":["maximum 3 evidence-backed points"],
 "negatives":["maximum 3 evidence-backed points"],
 "financial_snapshot": {{
  "revenue":null,"pat":null,"ebitda_margin":null,"debt":null,
  "roe":null,"roce":null,"eps":null,"pe":null
 }},
 "data_gaps":["missing metrics"],"sources_used":["URL"],
 "summary":"brief evidence-based assessment"
}}
Scores must be 0-100 or null if evidence is insufficient. Do not infer
missing data as zero. Treat unverified claims as unverified.

IPO data:
{json.dumps(ipo, ensure_ascii=False)}
"""
    response = get_llm().invoke([
        SystemMessage(content="You are a conservative IPO fundamental analyst. Separate facts from interpretation."),
        HumanMessage(content=prompt),
    ])
    analysis = extract_json(content_to_text(response.content))
    analysis["score_result"] = calculate_ipo_score(analysis.get("category_scores", {}))
    analysis["positives"] = (analysis.get("positives") or [])[:3]
    analysis["negatives"] = (analysis.get("negatives") or [])[:3]
    return analysis


def analysis_node(state: dict) -> dict:
    analysed, failures = [], []
    for ipo in state.get("ipos", []):
        try:
            analysed.append({"ipo": ipo, "analysis": analyse_one_ipo(ipo)})
        except Exception as exc:
            failures.append({"company_name": ipo.get("company_name", "Unknown"), "error": str(exc)})
    return {"analysed_ipos": analysed, "analysis_failures": failures}
