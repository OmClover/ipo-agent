import json
from datetime import datetime

import streamlit as st

from app.config import APP_NAME, OPENROUTER_API_KEY, TAVILY_API_KEY
from app.graph.workflow import ipo_graph
from app.ui.dashboard import render_results


st.set_page_config(page_title=APP_NAME, page_icon="📊", layout="wide")
st.title("📊 AI IPO Discovery & Evaluation Agent")
st.caption("Discover Indian IPOs that appear open and review source-grounded fundamentals.")

with st.sidebar:
    st.header("Configuration")
    st.write("LLM: OpenRouter")
    st.write("Web research: Tavily")
    st.info("Verify IPO status, dates and figures against official exchange and issuer documents.")

configured = bool(OPENROUTER_API_KEY and TAVILY_API_KEY)
if not configured:
    st.error("Configure OPENROUTER_API_KEY and TAVILY_API_KEY in .env before scanning.")

st.markdown(
    "Click **Scan Active IPOs** to discover issues, collect available information "
    "and generate a concise evaluation."
)
scan = st.button("🔎 Scan Active IPOs", type="primary", use_container_width=True, disabled=not configured)

if "ipo_scan_result" not in st.session_state:
    st.session_state.ipo_scan_result = None

if scan:
    try:
        with st.status("Running IPO discovery and analysis...", expanded=True) as status:
            st.write("Searching current Indian IPO information...")
            result = ipo_graph.invoke({})
            st.write(f'Found {len(result.get("ipos", []))} candidate active IPO(s).')
            st.write("Analysing available fundamentals and risks...")
            status.update(label="IPO scan completed", state="complete")
        st.session_state.ipo_scan_result = result
        st.session_state.scan_time = datetime.now().strftime("%d %b %Y, %I:%M %p")
    except Exception as exc:
        st.error(f"Scan failed: {exc}")

result = st.session_state.ipo_scan_result
if result:
    st.caption(f'Last scan: {st.session_state.get("scan_time", "Unknown")}')
    st.metric("Candidate active IPOs", len(result.get("ipos", [])))
    render_results(result.get("analysed_ipos", []))

    failures = result.get("analysis_failures", [])
    if failures:
        with st.expander(f"Analysis failures ({len(failures)})"):
            st.json(failures)

    uncertain = result.get("uncertain_items", [])
    if uncertain:
        with st.expander(f"Unverified IPO mentions ({len(uncertain)})"):
            for item in uncertain:
                st.write(f"- {item}")

    export_data = {"scan_time": st.session_state.get("scan_time"), "result": result}
    st.download_button(
        "Download scan results (JSON)",
        data=json.dumps(export_data, indent=2, ensure_ascii=False, default=str),
        file_name="ipo_analysis_results.json",
        mime="application/json",
    )

st.divider()
st.caption(
    "Research screening only. Scores are not investment advice, a buy/sell recommendation "
    "or a prediction of listing gains. Verify all IPO details independently."
)
