import json
from datetime import datetime
from zoneinfo import ZoneInfo

import streamlit as st

from app.config import APP_NAME, OPENROUTER_API_KEY, TAVILY_API_KEY
from app.graph.workflow import ipo_graph
from app.ui.dashboard import render_results

st.set_page_config(page_title=APP_NAME, page_icon="📈", layout="wide")
st.title("AI IPO Discovery & Evaluation Agent")
st.caption("Discover Indian Mainboard and SME IPOs that appear open for subscription, then review evidence-based fundamentals.")

with st.sidebar:
    st.header("Configuration")
    st.write("LLM: OpenRouter")
    st.write("Search: Tavily")
    st.info("Discovery is web-search based. Confirm issue status and financial figures using NSE/BSE and the issuer's RHP.")

configured = bool(OPENROUTER_API_KEY and TAVILY_API_KEY)
if not configured:
    st.error("Configure OPENROUTER_API_KEY and TAVILY_API_KEY in your local .env file.")
    st.code("cp .env.example .env")

st.markdown("Click the button to discover currently open IPOs and generate a structured screening report.")
scan = st.button("Scan Active IPOs", type="primary", use_container_width=True, disabled=not configured)

if "ipo_scan_result" not in st.session_state:
    st.session_state.ipo_scan_result = None

if scan:
    try:
        with st.status("Running discovery and analysis...", expanded=True) as status:
            st.write("Searching Mainboard and SME IPO listings...")
            result = ipo_graph.invoke({})
            st.write(f"Date-checked open candidates: {len(result.get('ipos', []))}")
            st.write("Analysing available fundamentals, valuation and risks...")
            status.update(label="Scan completed", state="complete")
        st.session_state.ipo_scan_result = result
        st.session_state.scan_time = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d %b %Y, %I:%M %p IST")
    except Exception as exc:
        st.error(f"Scan failed: {exc}")
        st.exception(exc)

result = st.session_state.ipo_scan_result
if result is not None:
    st.caption(f"Last scan: {st.session_state.get('scan_time', 'Unknown')}")
    st.metric("Date-checked active IPO candidates", len(result.get("ipos", [])))
    render_results(result.get("analysed_ipos", []))

    failures = result.get("analysis_failures", [])
    if failures:
        with st.expander(f"Analysis failures ({len(failures)})"):
            for failure in failures:
                st.write(f"**{failure.get('company_name', 'Unknown')}** — {failure.get('error', 'Unknown error')}")

    uncertain = result.get("uncertain_items", [])
    if uncertain:
        with st.expander(f"Unverified IPO mentions ({len(uncertain)})"):
            for item in uncertain:
                st.write(f"- {item}")

    payload = {"scan_time": st.session_state.get("scan_time"), "result": result}
    st.download_button(
        "Download scan results (JSON)",
        data=json.dumps(payload, indent=2, ensure_ascii=False, default=str),
        file_name="ipo_analysis_results.json",
        mime="application/json",
    )

st.divider()
st.caption("Screening tool only. Scores are not investment advice, buy/sell recommendations or predictions of listing gains. Verify all information independently.")
