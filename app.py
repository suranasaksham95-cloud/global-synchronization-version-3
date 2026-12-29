"""GSR Intelligence — Version 3.0 Streamlit Entrypoint (EMERGE 2027).

Run locally:
    streamlit run app.py
"""

from __future__ import annotations

import streamlit as st

from dashboard.pages import (
    render_country_sector_page,
    render_energy_page,
    render_evidence_page,
    render_extensions_page,
    render_lead_lag_page,
    render_overview_page,
    render_prediction_lab_page,
    render_reproducibility_page,
)
from dashboard.theme import apply_app_theme, render_v3_footer
from dashboard.v3_pages import render_monthly_gsr_page, render_multisector_page
from src.pipeline import run_full_pipeline

st.set_page_config(
    page_title="GSR Intelligence v3.0 — Global Synchronisation Risk (EMERGE 2027)",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_app_theme()


@st.cache_data(show_spinner="Loading GSR v3.0 analytics, multi-sector datasets & Ridge models...")
def load_pipeline_results() -> dict:
    return run_full_pipeline(ensure_data=False, export_outputs=False)


def main() -> None:
    st.sidebar.markdown("## GSR INTELLIGENCE")
    st.sidebar.caption("Version 3.0 · EMERGE 2027 Research Platform")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "Navigation",
        options=[
            "Research Overview",
            "Global Energy Intelligence",
            "Monthly GSR Intelligence",
            "Synchronisation Analysis",
            "Five-Country Risk Analysis",
            "Multi-Sector Impact Analysis",
            "AI Model Laboratory",
            "Historical Verification",
            "Uncertainty Analysis",
            "Research Evidence",
        ],
    )

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "**Country Validation Scope**\n"
        "- Original v1 Core (Validated): `IND`, `JPN`, `ZAF`\n"
        "- v2 Multi-Sector (4c): `IND`, `JPN`, `USA`, `ZAF`\n"
        "- v2 Agriculture-Only (5c): adds `CHN`\n"
        "- `CHN` Manufacturing (`NV.IND.MANF.KN`): unavailable\n\n"
        "**Sectoral Scope**\n"
        "- ML Validated: `Agriculture`, `Manufacturing`\n"
        "- Descriptive 5-Sector: adds `Transportation` (ICAO), `Electricity & Energy` (IEA), `ICT` (ITU)\n\n"
        "**Sources**\n"
        "- World Bank CMO Monthly (`1960–2026`)\n"
        "- World Bank WDI / ICAO / IEA / ITU (`2000–2024`)"
    )

    if st.sidebar.button("Recompute Pipeline & Exports"):
        st.cache_data.clear()
        run_full_pipeline(ensure_data=False, export_outputs=True)
        st.sidebar.success("Pipeline recomputed and v3.0 evidence exported.")

    try:
        data = load_pipeline_results()
    except FileNotFoundError as exc:
        st.error(
            f"Required processed dataset missing: {exc}\n\n"
            "Run `python -m src.data_pipeline`, `python -m src.five_country_pipeline`, and "
            "`python -m src.multisector_pipeline` with internet access to regenerate authentic datasets."
        )
        render_v3_footer()
        st.stop()

    page_map = {
        "Research Overview": render_overview_page,
        "Global Energy Intelligence": render_energy_page,
        "Monthly GSR Intelligence": render_monthly_gsr_page,
        "Synchronisation Analysis": render_lead_lag_page,
        "Five-Country Risk Analysis": render_country_sector_page,
        "Multi-Sector Impact Analysis": render_multisector_page,
        "AI Model Laboratory": render_prediction_lab_page,
        "Historical Verification": render_reproducibility_page,
        "Uncertainty Analysis": render_extensions_page,
        "Research Evidence": render_evidence_page,
    }
    page_map[page](data)

    # Persistent v3.0 footer across EVERY navigation page
    render_v3_footer()


if __name__ == "__main__":
    main()
