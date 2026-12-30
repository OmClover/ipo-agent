import pandas as pd
import streamlit as st


def render_results(results: list[dict]) -> None:
    if not results:
        st.info("No verified active IPOs were found in the search results.")
        return

    rows = []
    for item in results:
        ipo = item["ipo"]
        analysis = item.get("analysis", {})
        score = analysis.get("score_result", {})
        low, high = ipo.get("price_band_low"), ipo.get("price_band_high")
        price_band = f"₹{low:g}–₹{high:g}" if low is not None and high is not None else "Not available"
        rows.append({
            "Company": ipo.get("company_name"),
            "Type": ipo.get("ipo_type") or "Unknown",
            "Exchange": ipo.get("exchange") or "Unknown",
            "Closing date": ipo.get("closing_date") or "Not available",
            "Price band": price_band,
            "Issue size (₹ Cr)": ipo.get("issue_size_crore"),
            "Score": score.get("score"),
            "Data coverage (%)": score.get("coverage", 0),
            "Assessment": score.get("assessment", "Not analysed"),
        })

    st.subheader("Active IPO overview")
    st.dataframe(
        pd.DataFrame(rows).sort_values("Score", ascending=False, na_position="last"),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("IPO analysis")
    for item in results:
        ipo, analysis = item["ipo"], item.get("analysis", {})
        score = analysis.get("score_result", {})
        score_value = score.get("score")
        label = f'{ipo.get("company_name")} · {score_value if score_value is not None else "N/A"}/100'

        with st.expander(label):
            a, b, c = st.columns(3)
            a.metric("Assessment", score.get("assessment", "N/A"))
            b.metric("Data coverage", f'{score.get("coverage", 0)}%')
            c.metric("IPO type", ipo.get("ipo_type") or "Unknown")
            st.write(analysis.get("summary", "No summary available."))

            left, right = st.columns(2)
            with left:
                st.markdown("**Positives**")
                positives = analysis.get("positives", [])[:3]
                for point in positives:
                    st.markdown(f"- {point}")
                if not positives:
                    st.caption("No supported positives extracted.")
            with right:
                st.markdown("**Negatives**")
                negatives = analysis.get("negatives", [])[:3]
                for point in negatives:
                    st.markdown(f"- {point}")
                if not negatives:
                    st.caption("No supported negatives extracted.")

            st.markdown("**Financial snapshot**")
            st.json(analysis.get("financial_snapshot", {}))

            gaps = analysis.get("data_gaps", [])
            if gaps:
                st.warning("Data gaps: " + "; ".join(gaps))

            st.markdown("**Sources**")
            for url in analysis.get("sources_used") or ipo.get("source_urls") or []:
                st.markdown(f"- {url}")
