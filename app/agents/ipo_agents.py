import json
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo

from langchain_core.messages import HumanMessage, SystemMessage

from app.models.ipo import IPO
from app.services.llm import get_llm
from app.services.scoring_service import calculate_ipo_score
from app.tools.web_search import search_web

DISCOVERY_QUERIES = [
    "India IPO currently open for subscription today Mainboard NSE BSE issue closing date price band",
    "India SME IPO open for subscription today SME IPO issue closing date price band",
    "NSE public issues current IPO issues open subscription BSE public issues India",
]


def content_to_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(
            str(item.get("text", "")) if isinstance(item, dict) else str(item)
            for item in content
        )
    return str(content)


def extract_json(raw: str) -> dict:
    cleaned = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", raw.strip(), flags=re.I)
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start < 0 or end < start:
        raise ValueError("LLM response did not contain a JSON object.")
    return json.loads(cleaned[start:end + 1])


def parse_date(value):
    if not value:
        return None
    value = str(value).strip()
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d %b %Y", "%d %B %Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass
    return None


def discovery_node(state: dict) -> dict:
    searches = []
    for query in DISCOVERY_QUERIES:
        searches.append({"query": query, "result": search_web(query)})

    today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
    prompt = f"""
Today is {today.isoformat()} (India).
Find Indian IPOs (Mainboard and SME) whose subscription window is open TODAY.
Use only the supplied search results. Do not include upcoming, closed, listed,
withdrawn or expired IPOs. If the dates/status are unclear, put the mention in
uncertain_items instead of treating it as active.

Return valid JSON only:
{{
 "ipos": [{{
  "company_name":"string","symbol":null,"ipo_type":"Mainboard or SME",
  "exchange":"NSE/BSE/unknown","price_band_low":null,"price_band_high":null,
  "issue_size_crore":null,"opening_date":"YYYY-MM-DD or null",
  "closing_date":"YYYY-MM-DD or null","listing_date":null,
  "fresh_issue_crore":null,"offer_for_sale_crore":null,"lot_size":null,
  "drhp_url":null,"rhp_url":null,"status":"Open",
  "source_urls":["full URL"],"source_notes":"brief evidence"
 }}],
 "uncertain_items":["name and reason"]
}}
Use null for unknown numbers/dates. Do not fabricate. Each IPO must have a
credible source URL, opening and closing dates, and the dates must include
today. If an IPO's date format is ambiguous, do not include it in ipos.

Search results:
{json.dumps(searches, ensure_ascii=False, default=str)[:50000]}
"""
    response = get_llm().invoke([
        SystemMessage(content="You are a conservative Indian IPO data researcher. Never fabricate facts or URLs."),
        HumanMessage(content=prompt),
    ])
    data = extract_json(content_to_text(response.content))

    unique, uncertain = {}, list(data.get("uncertain_items") or [])
    for raw in data.get("ipos", []):
        try:
            ipo = IPO(**raw)
            opening, closing = parse_date(ipo.opening_date), parse_date(ipo.closing_date)
            if not opening or not closing or not (opening <= today <= closing):
                uncertain.append(f"{ipo.company_name}: subscription dates could not be verified as open today.")
                continue
            if not ipo.source_urls:
                uncertain.append(f"{ipo.company_name}: no source URL was provided.")
                continue
            key = (ipo.company_name.casefold().strip(), ipo.closing_date)
            unique[key] = ipo.model_dump()
        except Exception as exc:
            uncertain.append(f"Candidate omitted because its IPO details failed validation: {exc}")

    return {
        "ipos": list(unique.values()),
        "uncertain_items": uncertain,
        "discovery_searches": len(DISCOVERY_QUERIES),
    }


def analyse_one_ipo(ipo: dict) -> dict:
    company = ipo.get("company_name", "Unknown")
    evidence_queries = [
        f'"{company}" IPO RHP revenue profit loss balance sheet cash flow debt ROE ROCE',
        f'"{company}" IPO valuation EPS P/E price band issue price RHP financial statements',
    ]
    evidence = []
    for query in evidence_queries:
        evidence.append({"query": query, "result": search_web(query)})

    prompt = f"""
Analyse this Indian IPO using the IPO details and the attached search evidence.
Prefer issuer RHP/DRHP, audited financial statements, NSE/BSE and SEBI sources.
Do not invent financial figures, valuation multiples, dates or management facts.
If a figure is not supported by the evidence, return null and list it in
data_gaps. Cite URLs that actually appear in the supplied evidence.

Return valid JSON only:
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
 "data_gaps":["missing metrics"],"sources_used":["full URL"],
 "summary":"brief evidence-based assessment"
}}
Category scores must be 0-100 or null when evidence is insufficient.
A high score must be supported by positive evidence, not simply lack of negatives.
Do not confuse listing-gain speculation with fundamental attractiveness.

IPO details:
{json.dumps(ipo, ensure_ascii=False)}

Search evidence:
{json.dumps(evidence, ensure_ascii=False, default=str)[:45000]}
"""
    response = get_llm().invoke([
        SystemMessage(content="You are a cautious IPO fundamental analyst. Separate sourced facts from interpretation and never fabricate data."),
        HumanMessage(content=prompt),
    ])
    analysis = extract_json(content_to_text(response.content))
    analysis["score_result"] = calculate_ipo_score(analysis.get("category_scores", {}))
    analysis["positives"] = (analysis.get("positives") or [])[:3]
    analysis["negatives"] = (analysis.get("negatives") or [])[:3]
    analysis["sources_used"] = list(dict.fromkeys(analysis.get("sources_used") or []))
    analysis["evidence_searches"] = len(evidence_queries)
    return analysis


def analysis_node(state: dict) -> dict:
    analysed, failures = [], []
    for ipo in state.get("ipos", []):
        try:
            analysed.append({"ipo": ipo, "analysis": analyse_one_ipo(ipo)})
        except Exception as exc:
            failures.append({"company_name": ipo.get("company_name", "Unknown"), "error": str(exc)})
    return {"analysed_ipos": analysed, "analysis_failures": failures}
