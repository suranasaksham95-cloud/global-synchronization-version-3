"""Dedicated v3.0 Streamlit pages:
1. Monthly GSR Intelligence & Risk Overview (incl. 1-month-ahead outlook)
2. Multi-Sector Impact Analysis (5 sectors across 5 countries)
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from dashboard.charts import (
    plot_five_country_series,
    plot_monthly_family_gsr,
    plot_monthly_gsr_heatmap,
    plot_monthly_gsr_outlook,
    plot_monthly_gsr_timeline,
    plot_multisector_associations,
)
from dashboard.theme import render_kpi_card
from src.energy_analytics import compute_training_only_thresholds


def _dl_btn(df: pd.DataFrame, filename: str, label: str, key: str) -> None:
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key,
    )


def render_monthly_gsr_page(data: dict[str, Any]) -> None:
    """Dedicated Section 3 & 4: Monthly GSR Intelligence, Heatmap & Risk Outlook."""
    st.markdown(
        """
        <div class="gsr-hero">
            <h1>Monthly GSR Intelligence &amp; Risk Overview</h1>
            <p>
                Real-data monthly synchronisation tracking across six global energy benchmarks (1984–2026),
                Oil / Natural Gas / Coal family scores, year-vs-month heatmap, historical crisis timeline,
                and chronological 1-month-ahead Ridge outlook.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    energy = data["energy"]
    flags = energy["shock_flags"]
    maj = energy["major_events"]

    min_yr = int(flags.index.year.min())
    max_yr = int(flags.index.year.max())
    yr_range = st.slider("Inspect Monthly Window (Years)", min_yr, max_yr, (2000, max_yr), key="mgsr_yr")
    flags_view = flags.loc[(flags.index.year >= yr_range[0]) & (flags.index.year <= yr_range[1])]

    # E. Monthly GSR Overview Metrics
    avg_gsr = float(flags_view["Six_Market_GSR"].mean())
    max_gsr = float(flags_view["Six_Market_GSR"].max())
    max_dt = flags_view["Six_Market_GSR"].idxmax().strftime("%Y-%m")
    months_2plus = int((flags_view["Markets_In_Disruption"] >= 2).sum())
    months_3plus = int((flags_view["Markets_In_Disruption"] >= 3).sum())

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card("Average Monthly GSR", f"{avg_gsr:.2f}%", f"{yr_range[0]}–{yr_range[1]} ({len(flags_view)} mo)")
    with k2:
        render_kpi_card("Maximum Monthly GSR", f"{max_gsr:.1f}%", f"Peak month: {max_dt}")
    with k3:
        render_kpi_card("Simultaneous Shocks (≥2)", f"{months_2plus} mo", f"{(months_2plus/max(len(flags_view),1))*100:.1f}% of months")
    with k4:
        render_kpi_card("High-Risk Months (≥3)", f"{months_3plus} mo", "High-synchronisation events")

    # A. Monthly GSR Calculation & Timeline
    st.markdown('<div class="gsr-section-title">A. Monthly GSR Calculation &amp; Trend</div>', unsafe_allow_html=True)
    st.caption(
        "**Formula:** `Monthly GSR (%) = (Number of shocked energy markets / 6) × 100` using training-only 95th-percentile shock thresholds. "
        "Risk classes: Low (0 markets, 0%), Moderate (1 market, 16.7%), Elevated (2 markets, 33.3%), High (3+ markets, ≥50%)."
    )
    st.plotly_chart(plot_monthly_gsr_timeline(flags_view), width="stretch")

    c_hi, c_lo = st.columns(2)
    with c_hi:
        st.markdown("**Highest Synchronisation Months (Selected Window)**")
        top_m = (
            flags_view[["Markets_In_Disruption", "Six_Market_GSR", "Monthly_Risk_Level", "Sample_Split"]]
            .sort_values(["Markets_In_Disruption", "Six_Market_GSR"], ascending=False)
            .head(8)
            .reset_index()
        )
        top_m["Date"] = top_m["Date"].dt.strftime("%Y-%m")
        st.dataframe(top_m.round(2), width="stretch", hide_index=True)
    with c_lo:
        st.markdown("**Monthly Risk Classification Distribution (Selected Window)**")
        risk_dist = (
            flags_view["Monthly_Risk_Level"]
            .value_counts()
            .rename_axis("Monthly_Risk_Classification")
            .reset_index(name="Months")
        )
        st.dataframe(risk_dist, width="stretch", hide_index=True)

    # B. Monthly Energy-Family Synchronisation
    st.markdown('<div class="gsr-section-title">B. Monthly Energy-Family Synchronisation</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="gsr-callout">
            <strong>Exact Family Denominators (Non-Arbitrary):</strong>
            <strong>Oil</strong> (denominator = <code>1</code>: Brent crude → 0% or 100%);
            <strong>Natural Gas</strong> (denominator = <code>3</code>: US gas, European gas, Japan LNG → 0%, 33.3%, 66.7%, 100%);
            <strong>Coal</strong> (denominator = <code>2</code>: Australian coal, South African coal → 0%, 50%, 100%).
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.plotly_chart(plot_monthly_family_gsr(flags_view), width="stretch")

    # C. Monthly Synchronisation Heatmap
    st.markdown('<div class="gsr-section-title">C. Year-vs-Month Synchronisation Heatmap</div>', unsafe_allow_html=True)
    hm_df = energy["monthly_gsr_heatmap"]
    hm_sub = hm_df.loc[(hm_df.index >= yr_range[0]) & (hm_df.index <= yr_range[1])]
    st.plotly_chart(plot_monthly_gsr_heatmap(hm_sub), width="stretch")

    # D. Historical Monthly Disruption Timeline
    st.markdown('<div class="gsr-section-title">D. Historical Monthly Disruption Timeline (≥ 3 Markets Shocked)</div>', unsafe_allow_html=True)
    maj_view = maj[(maj["Year"] >= yr_range[0]) & (maj["Year"] <= yr_range[1])]
    st.dataframe(
        maj_view[
            ["Date", "Markets_In_Disruption", "Six_Market_GSR_Pct", "Shocked_Markets", "Affected_Energy_Families", "Sample_Split"]
        ],
        width="stretch",
        hide_index=True,
    )

    # Section 4: Monthly GSR Prediction & Risk Outlook
    st.markdown('<div class="gsr-section-title">E. Chronological 1-Month-Ahead Monthly GSR Outlook</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="gsr-warning">
            <strong>Methodological Scope &amp; Limitations:</strong> Evaluated strictly on the chronological
            held-out test split (<code>2018-05` to `2026-11</code>, n = 103) using lagged GSR (<code>t−1..t−3</code>)
            and backward-looking volatility (<code>t−1</code>) only — zero future leakage. This shows historical
            out-of-sample 1-month estimates alongside uncalibrated training residual P10–P90 spread,
            <strong>not</strong> guaranteed multi-month crisis forecasts.
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.dataframe(energy["monthly_outlook_metrics"].round(3), width="stretch", hide_index=True)
    st.plotly_chart(plot_monthly_gsr_outlook(energy["monthly_outlook_series"]), width="stretch")

    # F. CSV Downloads
    st.markdown('<div class="gsr-section-title">F. Monthly GSR CSV Evidence Downloads</div>', unsafe_allow_html=True)
    d1, d2, d3, d4 = st.columns(4)
    with d1:
        _dl_btn(energy["monthly_gsr_table"], "monthly_gsr_scores.csv", "monthly_gsr_scores.csv", "mgsr_dl1")
    with d2:
        _dl_btn(energy["monthly_family_table"], "monthly_family_scores.csv", "monthly_family_scores.csv", "mgsr_dl2")
    with d3:
        _dl_btn(maj, "historical_monthly_events.csv", "historical_monthly_events.csv", "mgsr_dl3")
    with d4:
        _dl_btn(energy["monthly_outlook_series"], "monthly_gsr_outlook_series.csv", "monthly_gsr_outlook_series.csv", "mgsr_dl4")


def render_multisector_page(data: dict[str, Any]) -> None:
    """Dedicated Section 6: Five-Sector Impact Analysis (Authentic WDI/ICAO/IEA/ITU)."""
    st.markdown(
        """
        <div class="gsr-hero">
            <h1>Multi-Sector Impact Analysis (Five Sector Dimensions)</h1>
            <p>
                Strictly distinguishes our experimentally evaluated Ridge regression targets
                (<strong>Agriculture</strong> and <strong>Manufacturing</strong>) from newly integrated
                authentic descriptive &amp; associational datasets (<strong>Transportation</strong>,
                <strong>Electricity &amp; Energy</strong>, and <strong>ICT</strong>).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ms = data.get("multisector", {})
    if not ms.get("available"):
        st.error("Multi-sector datasets not found. Run `python -m src.multisector_pipeline`.")
        return

    st.markdown(
        """
        <div class="gsr-warning">
            <strong>Descriptive Association vs Predictive Validation:</strong> Only
            <strong>Agriculture</strong> and <strong>Manufacturing</strong> have been trained and validated
            in the Ridge regression experiments. <strong>Transportation</strong> (ICAO air transport),
            <strong>Electricity &amp; Energy</strong> (IEA), and <strong>ICT</strong> (ITU) present authentic
            historical trends and lag-1 energy-shock correlations (non-causal) — not predictive ML claims.
        </div>
        """,
        unsafe_allow_html=True,
    )

    wide = ms["wide"]
    cov = ms["coverage"]
    assoc = ms["associations"]

    sector_summary = [
        {
            "Sector": "1. Agriculture",
            "Source_Institution": "World Bank WDI (National Accounts)",
            "Primary_Codes": "NV.AGR.TOTL.KN, NV.AGR.TOTL.ZS",
            "5_Country_Coverage": "125 / 125 yrs (2000–2024)",
            "Analytical_Status": "Experimentally Evaluated (v1 3c + v2 5c Ridge Models)",
        },
        {
            "Sector": "2. Manufacturing",
            "Source_Institution": "World Bank WDI (National Accounts)",
            "Primary_Codes": "NV.IND.MANF.KN (CHN 0/25), NV.IND.MANF.ZS (121/125)",
            "5_Country_Coverage": "100/125 const LCU · 121/125 % GDP",
            "Analytical_Status": "Experimentally Evaluated (v1 3c + v2 4c; CHN descriptive % GDP)",
        },
        {
            "Sector": "3. Transportation",
            "Source_Institution": "ICAO via World Bank WDI",
            "Primary_Codes": "IS.AIR.PSGR, IS.AIR.GOOD.MT.K1 (NV.SRV.TRAN.KN = 0/125)",
            "5_Country_Coverage": "120 / 125 yrs (2000–2023)",
            "Analytical_Status": "Descriptive & Lag-1 Shock Association Only",
        },
        {
            "Sector": "4. Electricity & Energy",
            "Source_Institution": "IEA / UNSD via World Bank WDI",
            "Primary_Codes": "EG.USE.ELEC.KH.PC, EG.ELC.RNEW.ZS, EG.IMP.CONS.ZS",
            "5_Country_Coverage": "125/125 (Elec/Imp) · 110/125 (Renew)",
            "Analytical_Status": "Descriptive, Exposure & Lag-1 Shock Association",
        },
        {
            "Sector": "5. ICT",
            "Source_Institution": "ITU via World Bank WDI",
            "Primary_Codes": "IT.NET.USER.ZS, IT.CEL.SETS.P2",
            "5_Country_Coverage": "125/125 (Internet) · 124/125 (Mobile)",
            "Analytical_Status": "Descriptive & Lag-1 Shock Association Only",
        },
    ]
    st.dataframe(pd.DataFrame(sector_summary), width="stretch", hide_index=True)

    sector_pick = st.selectbox(
        "Inspect Sector Dimension",
        options=["Agriculture", "Manufacturing", "Transportation", "Electricity & Energy", "ICT"],
        key="ms_sector_pick",
    )

    sec_cov = cov[cov["Sector"] == sector_pick]
    sec_assoc = assoc[assoc["Sector"] == sector_pick]

    ind_map = {
        "Agriculture": ("Agriculture_Value_Added_ConstLCU", "Constant LCU"),
        "Manufacturing": ("Manufacturing_Pct_GDP", "% of GDP (covers all 5 incl. CHN)"),
        "Transportation": ("Transport_Air_Passengers", "Air Passengers Carried"),
        "Electricity & Energy": ("Electricity_Consumption_kWh_PerCapita", "kWh per Capita"),
        "ICT": ("ICT_Internet_Users_Pct", "Internet Users (% of Population)"),
    }
    col_name, unit_lbl = ind_map[sector_pick]

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(
            plot_five_country_series(
                wide,
                col_name,
                f"{sector_pick} — Authentic Historical Trajectory (5 Countries)",
                unit_lbl,
            ),
            width="stretch",
        )
    with c2:
        st.plotly_chart(plot_multisector_associations(assoc, sector_pick), width="stretch")

    st.markdown(f"**{sector_pick} — Country Coverage & Missing Observations (2000–2024)**")
    st.dataframe(sec_cov, width="stretch", hide_index=True)

    st.markdown(f"**{sector_pick} — Lag-1 Energy-Shock Associations (Non-Causal)**")
    st.dataframe(sec_assoc.round(4), width="stretch", hide_index=True)

    d1, d2 = st.columns(2)
    with d1:
        _dl_btn(sec_assoc, f"multisector_{sector_pick.lower().replace(' ', '_')}_associations.csv", "Download Sector Associations CSV", "dl_ms_assoc")
    with d2:
        _dl_btn(cov, "DATA_COVERAGE_REPORT.csv", "Download Full Coverage Report CSV", "dl_ms_cov")
