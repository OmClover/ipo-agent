import pandas as pd
import streamlit as st


def render_results(results: list[dict]) -> None:
    if not results:
        st.info("No IPOs could be verified as open today from the available search evidence.")
        return

    rows = []
    for item in results:
        ipo, analysis = item["ipo"], item.get("analysis", {})
        score = analysis.get("score_result", {})
        low, high = ipo.get("price_band_low"), ipo.get("price_band_high")
        band = f"₹{low:g}–₹{high:g}" if low is not None and high is not None else "Not available"
        rows.append({
            "Company": ipo.get("company_name"),
            "IPO type": ipo.get("ipo_type") or "Unknown",
            "Exchange": ipo.get("exchange") or "Unknown",
            "Closing date": ipo.get("closing_date") or "Unknown",
            "Price band": band,
            "Issue size (₹ Cr)": ipo.get("issue_size_crore"),
            "Score / 100": score.get("score"),
            "Coverage (%)": score.get("coverage", 0),
            "Assessment": score.get("assessment", "Not analysed"),
        })

    st.subheader("Active IPO overview")
    frame = pd.DataFrame(rows).sort_values("Score / 100", ascending=False, na_position="last")
    st.dataframe(frame, use_container_width=True, hide_index=True)

    st.subheader("Company-level analysis")
    for item in results:
        ipo, analysis = item["ipo"], item.get("analysis", {})
        score = analysis.get("score_result", {})
        value = score.get("score")
        title = f"{ipo.get('company_name')} · {value if value is not None else 'N/A'}/100"
        with st.expander(title):
            c1, c2, c3 = st.columns(3)
            c1.metric("Assessment", score.get("assessment", "N/A"))
            c2.metric("Data coverage", f"{score.get('coverage', 0)}%")
            c3.metric("IPO type", ipo.get("ipo_type") or "Unknown")
            st.write(analysis.get("summary") or "No summary available.")

            left, right = st.columns(2)
            with left:
                st.markdown("**Positives (maximum 3)**")
                for point in analysis.get("positives", [])[:3]:
                    st.markdown(f"- {point}")
            with right:
                st.markdown("**Negatives (maximum 3)**")
                for point in analysis.get("negatives", [])[:3]:
                    st.markdown(f"- {point}")

            st.markdown("**Financial snapshot**")
            st.json(analysis.get("financial_snapshot") or {})
            gaps = analysis.get("data_gaps") or []
            if gaps:
                st.warning("Data gaps: " + "; ".join(gaps))

            st.markdown("**Source references**")
            urls = analysis.get("sources_used") or ipo.get("source_urls") or []
            for url in urls:
                st.markdown(f"- {url}")
            if ipo.get("rhp_url"):
                st.markdown(f"- [Issuer RHP]({ipo['rhp_url']})")
            if ipo.get("drhp_url"):
                st.markdown(f"- [Issuer DRHP]({ipo['drhp_url']})")
