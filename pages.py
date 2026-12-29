"""Modular Streamlit page renderers for GSR Intelligence (EMERGE 2027 5-Country Edition)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import streamlit as st

from dashboard.charts import (
    plot_actual_vs_predicted,
    plot_actual_vs_predicted_simple,
    plot_backtest_trajectory,
    plot_five_country_series,
    plot_gsr_timeseries,
    plot_jaccard_heatmap,
    plot_lead_lag_bar,
    plot_market_prices_indexed,
    plot_market_volatility,
    plot_model_metric_comparison,
    plot_monthly_family_gsr,
    plot_monthly_gsr_timeline,
    plot_sector_model_comparison,
    plot_shock_distribution,
)
from dashboard.theme import render_kpi_card
from src.config import (
    COUNTRIES as ORIG_COUNTRIES,
    ENERGY_MARKETS,
    EVIDENCE_EXPORTS_DIR,
    MARKET_LABELS,
    OUTPUTS_DIR,
    PROCESSED_DATA_DIR,
)
from src.five_country_pipeline import (
    FIVE_COUNTRIES,
    FIVE_COUNTRY_OUT_DIR,
    FIVE_COUNTRY_PROCESSED_DIR,
)
from src.modelling import EXTENSION_MODEL_SPECS, ORIGINAL_MODEL_SPECS
from src.prediction_engine import (
    compute_subset_metrics,
    get_model_coefficients,
    predict_custom_scenario,
)


def _download_csv_button(df: pd.DataFrame, filename: str, label: str, key: str) -> None:
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
        key=key,
    )


def _render_reliability_guide(train_n: int, test_n: int) -> None:
    """Plain-language explanation of MAE, RMSE, sample sizes, and estimate caveats."""
    with st.expander("Prediction Reliability & Metric Interpretation Guide", expanded=False):
        st.markdown(
            f"""
            - **MAE (Mean Absolute Error, percentage points):** Average magnitude of prediction error (`|Actual − Predicted|`). Lower is better.
            - **RMSE (Root Mean Squared Error, percentage points):** Penalizes **larger outlier prediction errors** (such as sudden 2020 pandemic contractions) more heavily than MAE. When RMSE is noticeably above MAE, a few large errors are driving total error.
            - **Sample Sizes:** Current selection uses **{train_n}** training observations and **{test_n}** held-out testing observations. Because annual economic series are short, results are sensitive to outlier years and single-country R² values should be interpreted cautiously.
            - **Estimates, Not Guarantees:** All model outputs are linear regularized **statistical estimates**, not guaranteed economic outcomes. Neither `Synchronisation_Aware` nor `Family_Aware` beat `Baseline` overall on the holdout sets.
            """
        )


# ─────────────────────────────────────────────────────────────────────────────
# A. RESEARCH OVERVIEW
# ─────────────────────────────────────────────────────────────────────────────
def render_overview_page(data: dict[str, Any]) -> None:
    st.markdown(
        """
        <div class="gsr-hero">
            <h1>Global Synchronisation Risk (GSR) — Research Intelligence</h1>
            <p>
                Understanding Global Energy Disruptions and Economic Vulnerability · EMERGE 2027 Observer Edition.
                Demonstrates our preserved three-country Ridge regression study (India, Japan, South Africa),
                the monthly-to-annual shock pipeline, and clearly separated five-country dataset expansion (USA, China).
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    energy = data["energy"]
    modelling = data["modelling"]
    panel_v1 = data["model_panel"]
    v2 = data.get("five_country", {})
    orig_overall = modelling["original_overall"]
    baseline_mae = float(orig_overall.loc[orig_overall["Model"] == "Baseline", "MAE"].iloc[0])
    ev_cmp = modelling["evidence_overall_comparison"]
    max_mae_diff = float(ev_cmp["MAE_Diff_Recomputed_Minus_Saved"].abs().max())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Common Energy Sample",
            f"{len(energy['returns_common'])} mo",
            f"{energy['returns_common'].index.min().strftime('%Y-%m')} to {energy['returns_common'].index.max().strftime('%Y-%m')}",
        )
    with c2:
        render_kpi_card(
            "Original v1 Validation",
            "3 Countries",
            f"IND, JPN, ZAF · {len(panel_v1)} rows (2002–2024)",
        )
    with c3:
        render_kpi_card(
            "v1 Best Holdout Model",
            "Baseline",
            f"MAE {baseline_mae:.3f} pp (n = 42) · Audit Δ {max_mae_diff:.6f}",
        )
    with c4:
        v2_rows = len(v2["panel_comparable"]) if v2.get("available") else 0
        render_kpi_card(
            "v2 Expansion Track",
            f"{v2_rows} / 115 rows",
            "92 multi-sector (4c) · 115 Agriculture (5c)",
        )

    st.markdown(
        """
        <div class="gsr-callout">
            <strong>Core Empirical Finding:</strong> Across both the original three-country holdout
            (<code>IND, JPN, ZAF</code>; n = 42) and the expanded comparable four-country holdout
            (<code>IND, JPN, USA, ZAF</code>; n = 56), simpler <em>Baseline</em> Ridge regression achieves lower
            overall MAE than <em>Exposure_Aware</em>, <em>Synchronisation_Aware</em>, and <em>Family_Aware</em>.
            Predictions are statistical estimates — never guaranteed outcomes — and this result is reported honestly.
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Objective, Problem, Methodology
    o1, o2, o3 = st.columns(3)
    with o1:
        st.markdown("**Research Problem**")
        st.write(
            "Traditional energy-macro studies often examine crude oil alone. Real energy crises frequently "
            "involve simultaneous price surges across oil, natural gas, coal, and LNG."
        )
    with o2:
        st.markdown("**Research Objective**")
        st.write(
            "Measure cross-market energy shock synchronisation and test rigorously whether synchronisation "
            "and energy-family indicators improve short-horizon Agriculture and Manufacturing growth estimates."
        )
    with o3:
        st.markdown("**Methodology & Leakage Control**")
        st.write(
            "Training-only 95th-percentile monthly shock thresholds (first 80% of energy returns), strictly "
            "lagged (t−1) annual features, and chronological train (2002–2017) / test (2018–2024) splits."
        )

    # Monthly -> Annual Processing Pipeline
    st.markdown('<div class="gsr-section-title">Monthly-to-Annual Processing Pipeline</div>', unsafe_allow_html=True)
    st.info(
        "**End-to-End Flow:** "
        "Monthly energy-price observations (6 benchmarks, 1984–2026) → "
        "Monthly shock detection (training-only 95th-pct thresholds) → "
        "Oil / Gas / Coal family classification → "
        "Annual shock-feature aggregation (strictly lagged t−1) → "
        "Annual country-level economic dataset (World Bank WDI) → "
        "Ridge Regression training (2002–2017) → "
        "Chronological testing (2018–2024) → "
        "Economic growth estimates (MAE / RMSE evaluated)."
    )

    # Sectoral Alignment Table: Experimentally Evaluated vs Proposed Future Framework
    st.markdown('<div class="gsr-section-title">Sectoral Alignment: Experimentally Evaluated vs Future Framework</div>', unsafe_allow_html=True)
    sec_align_rows = [
        {
            "Sector": "Agriculture",
            "Alignment_Status": "Currently Experimentally Evaluated",
            "World_Bank_Indicator": "NV.AGR.TOTL.KN (constant LCU YoY %)",
            "Validation_Scope": "Validated in v1 (IND, JPN, ZAF), v2 4-country, and v2 5-country Agriculture-only.",
        },
        {
            "Sector": "Manufacturing",
            "Alignment_Status": "Currently Experimentally Evaluated",
            "World_Bank_Indicator": "NV.IND.MANF.KN (constant LCU YoY %)",
            "Validation_Scope": "Validated in v1 (IND, JPN, ZAF) and v2 4-country (IND, JPN, USA, ZAF). CHN unavailable in WDI.",
        },
        {
            "Sector": "Transportation",
            "Alignment_Status": "Proposed Future Framework Expansion (NOT Evaluated)",
            "World_Bank_Indicator": "NV.SRV.TRAN.KN (0/125 observations in WDI)",
            "Validation_Scope": "Not modelled or validated; requires compatible historical data before testing.",
        },
        {
            "Sector": "International Trade",
            "Alignment_Status": "Proposed Future Framework Expansion (NOT Evaluated)",
            "World_Bank_Indicator": "Future framework extension",
            "Validation_Scope": "Conceptual framework only; no model training or validation performed yet.",
        },
    ]
    st.dataframe(pd.DataFrame(sec_align_rows), width="stretch", hide_index=True)

    # 3-tier Country Experimental Scope Table
    st.markdown('<div class="gsr-section-title">Country-Level Experimental Scope (Three Distinct Validation Tiers)</div>', unsafe_allow_html=True)
    st.caption(
        "1) **Original v1 Core (`IND, JPN, ZAF`):** fully validated on Agriculture + Manufacturing (69 rows). "
        "2) **Expanded 5-Country Dataset (`IND, JPN, ZAF, USA, CHN`):** authentic World Bank WDI downloaded 2000–2024; `CHN` lacks `NV.IND.MANF.KN`. "
        "3) **New v2 Experiments:** 4-country multi-sector (`IND, JPN, USA, ZAF`; 92 rows) and 5-country Agriculture-only (`115` rows). Full 5-country Manufacturing validation remains pending."
    )
    status_rows = [
        {
            "Country": "India",
            "Code": "IND",
            "Validation_Tier": "1 · Original v1 Experimental Validation",
            "Energy_Dependency": "25/25 yrs (2000–2024)",
            "Agriculture": "25/25 yrs (Validated v1 & v2)",
            "Manufacturing": "25/25 yrs (Validated v1 & v2)",
            "Future_Sectors_Transport_Trade": "Not evaluated",
        },
        {
            "Country": "Japan",
            "Code": "JPN",
            "Validation_Tier": "1 · Original v1 Experimental Validation",
            "Energy_Dependency": "25/25 yrs (2000–2024)",
            "Agriculture": "25/25 yrs (Validated v1 & v2)",
            "Manufacturing": "25/25 yrs (Validated v1 & v2)",
            "Future_Sectors_Transport_Trade": "Not evaluated",
        },
        {
            "Country": "South Africa",
            "Code": "ZAF",
            "Validation_Tier": "1 · Original v1 Experimental Validation",
            "Energy_Dependency": "25/25 yrs (2000–2024)",
            "Agriculture": "25/25 yrs (Validated v1 & v2)",
            "Manufacturing": "25/25 yrs (Validated v1 & v2)",
            "Future_Sectors_Transport_Trade": "Not evaluated",
        },
        {
            "Country": "United States",
            "Code": "USA",
            "Validation_Tier": "3 · Newly Evaluated v2 Expansion",
            "Energy_Dependency": "25/25 yrs (2000–2024)",
            "Agriculture": "25/25 yrs (Validated v2)",
            "Manufacturing": "25/25 yrs (Validated v2)",
            "Future_Sectors_Transport_Trade": "Not evaluated",
        },
        {
            "Country": "China",
            "Code": "CHN",
            "Validation_Tier": "2/3 · Dataset Integrated (Ag Validated; Mfg Unavailable in WDI)",
            "Energy_Dependency": "25/25 yrs (2000–2024)",
            "Agriculture": "25/25 yrs (Validated v2 Ag-All5)",
            "Manufacturing": "0/25 yrs (Unavailable in WDI — Pending)",
            "Future_Sectors_Transport_Trade": "Not evaluated",
        },
    ]
    st.dataframe(pd.DataFrame(status_rows), width="stretch", hide_index=True)

    col_left, col_right = st.columns([1.3, 1.0])
    with col_left:
        st.plotly_chart(plot_gsr_timeseries(energy["shock_flags"]), width="stretch")
    with col_right:
        st.plotly_chart(
            plot_model_metric_comparison(
                orig_overall,
                metric="MAE",
                title="v1 Original Four Models — Overall Holdout MAE (n = 42)",
            ),
            width="stretch",
        )

    st.markdown('<div class="gsr-section-title">Three Distinct GSR Definitions (Documented Separately)</div>', unsafe_allow_html=True)
    d1, d2, d3 = st.columns(3)
    with d1:
        render_kpi_card(
            "1 · Six-Market Monthly Score",
            "0 – 100%",
            "Fraction of 6 benchmarks above their training-only 95th-percentile monthly return.",
        )
    with d2:
        render_kpi_card(
            "2 · Four-Bucket Monthly Score",
            "0 – 100%",
            "Oil, Natural Gas (US/EU), Coal (AU/ZA), and LNG (Japan) weighted equally at 25% each.",
        )
    with d3:
        render_kpi_card(
            "3 · Three-Family Annual Features",
            "Annual counts",
            "Oil, Natural Gas (incl. Japan LNG), and Coal shock-month counts lagged by 1 year.",
        )


# ─────────────────────────────────────────────────────────────────────────────
# B. GLOBAL ENERGY INTELLIGENCE
# ─────────────────────────────────────────────────────────────────────────────
def render_energy_page(data: dict[str, Any]) -> None:
    st.markdown('<div class="gsr-section-title">Global Energy Intelligence — Six Benchmarks & Disruption Detection</div>', unsafe_allow_html=True)
    energy = data["energy"]
    cols_all = list(ENERGY_MARKETS.values())

    c_sel, c_yr = st.columns([2.2, 1.0])
    with c_sel:
        selected = st.multiselect(
            "Select energy benchmarks to display",
            options=cols_all,
            default=cols_all,
            format_func=lambda c: MARKET_LABELS.get(c, c),
        )
    with c_yr:
        min_yr = int(energy["prices_common"].index.year.min())
        max_yr = int(energy["prices_common"].index.year.max())
        yr_range = st.slider("Historical Period (Years)", min_yr, max_yr, (2000, max_yr))

    if not selected:
        selected = cols_all

    mask = (energy["prices_common"].index.year >= yr_range[0]) & (
        energy["prices_common"].index.year <= yr_range[1]
    )
    prices_view = energy["prices_common"].loc[mask]
    vol_view = energy["volatility_common"].loc[mask]

    st.plotly_chart(plot_market_prices_indexed(prices_view, selected), width="stretch")
    st.plotly_chart(plot_market_volatility(vol_view, selected), width="stretch")

    c1, c2 = st.columns([1.15, 1.0])
    with c1:
        st.markdown("**Training-Only 95th-Percentile Shock Thresholds**")
        st.caption(
            f"Fitted strictly on the first 80% of common monthly returns "
            f"({energy['train_returns'].index.min().strftime('%Y-%m')} to "
            f"{energy['train_returns'].index.max().strftime('%Y-%m')}, n = {len(energy['train_returns'])}). "
            f"Test-period thresholds are never used."
        )
        t_df = energy["threshold_table"].copy()
        t_df["Training_95th_Pct_Threshold"] = t_df["Training_95th_Pct_Threshold"].round(4)
        st.dataframe(t_df, width="stretch", hide_index=True)
        _download_csv_button(
            t_df, "training_only_thresholds.csv", "Download Thresholds CSV", "dl_thresh"
        )
    with c2:
        st.plotly_chart(plot_shock_distribution(energy["shock_distribution"]), width="stretch")

    with st.expander("Data Validation Note: Why Shock Counts Differ From Early Notebook Audit (409 vs 374)", expanded=False):
        st.markdown(
            """
            Both distributions cover the **exact same 514 common observations** (`1984-02` to `2026-11`),
            and both use the 95th-percentile rule (`pct_change > q95`). They differ solely because of **which window computes the threshold**:
            - **Previously audited distribution (`0=409, 1=67, 2=29, 3=6, 4=2, 5=1`):** From original notebook Step 17 (`initial_synchronisation_distribution.csv`), where the 95th percentile was computed over the **full 514-month sample** (including post-2018 gas/LNG/coal spikes, e.g., European natural gas full-sample `q95 = 17.40%`).
            - **Current dashboard distribution (`0=374, 1=82, 2=36, 3=17, 4=4, 5=1`):** Uses **leakage-safe training-only 95th-percentile thresholds** fitted strictly on the first 80% (`411` months, `1984-02` to `2018-04`, e.g., European natural gas training `q95 = 8.87%`) and applied across all 514 months. Post-2018 energy volatility therefore produces more threshold exceedances in the held-out period.
            """
        )
        reconcile_df = energy["shock_distribution_reconciliation"].rename(
            columns={
                "Number_of_Markets_in_Disruption": "Shocked_Markets",
                "Months": "Training_Only_q95_Months",
                "Full_Sample_q95_Months": "Full_Sample_q95_Months",
            }
        )
        st.dataframe(reconcile_df, width="stretch", hide_index=True)

    # ── NEW TARGETED SECTION: MONTHLY SYNCHRONISATION ANALYSIS ───────────────
    st.markdown('<div class="gsr-section-title">Monthly Synchronisation Analysis</div>', unsafe_allow_html=True)
    flags_view = energy["shock_flags"].loc[
        (energy["shock_flags"].index.year >= yr_range[0])
        & (energy["shock_flags"].index.year <= yr_range[1])
    ]

    # 1. Monthly GSR Score timeline
    st.markdown("**1. Monthly GSR Score** — `Monthly GSR = (Number of shocked markets / 6) × 100`")
    st.plotly_chart(plot_monthly_gsr_timeline(flags_view), width="stretch")

    # 2. Monthly Energy Family Synchronisation (Oil, Natural Gas, Coal)
    st.markdown("**2. Monthly Energy-Family Synchronisation (Oil, Natural Gas, Coal)**")
    st.caption(
        "Intra-family score = `(shocked benchmarks in family / family benchmark count) × 100`: "
        "**Oil** (denominator = `1`: Brent crude → 0% or 100%), "
        "**Natural Gas** (denominator = `3`: US natural gas, European natural gas, Japan LNG → 0%, 33.3%, 66.7%, 100%), "
        "**Coal** (denominator = `2`: Australian coal, South African coal → 0%, 50%, 100%)."
    )
    st.plotly_chart(plot_monthly_family_gsr(flags_view), width="stretch")

    # 3. Historical Monthly Events
    st.markdown("**3. Historical Monthly Disruption Events (≥ 3 Markets Simultaneously Shocked)**")
    maj_all = energy["major_events"]
    maj_view = maj_all[(maj_all["Year"] >= yr_range[0]) & (maj_all["Year"] <= yr_range[1])]
    st.caption(
        f"Showing **{len(maj_view)}** significant monthly disruption events within `{yr_range[0]}–{yr_range[1]}` "
        f"(total **{len(maj_all)}** across full 514-month history)."
    )
    st.dataframe(
        maj_view[
            [
                "Date",
                "Year",
                "Month",
                "Markets_In_Disruption",
                "Six_Market_GSR_Pct",
                "Shocked_Markets",
                "Affected_Energy_Families",
                "Sample_Split",
            ]
        ],
        width="stretch",
        hide_index=True,
    )

    # 4. Evidence Downloads
    st.markdown("**4. Download Monthly Synchronisation Evidence (CSV)**")
    dl1, dl2, dl3 = st.columns(3)
    with dl1:
        _download_csv_button(
            energy["monthly_gsr_table"],
            "monthly_gsr_scores.csv",
            "Download Monthly GSR Scores CSV",
            "dl_e_mgsr",
        )
    with dl2:
        _download_csv_button(
            energy["monthly_family_table"],
            "monthly_energy_family_scores.csv",
            "Download Monthly Family Scores CSV",
            "dl_e_mfam",
        )
    with dl3:
        _download_csv_button(
            maj_all,
            "historical_monthly_disruption_events.csv",
            "Download Historical Events CSV",
            "dl_e_mev",
        )

    st.markdown('<div class="gsr-section-title">Annual Energy Disruption Summary</div>', unsafe_allow_html=True)
    ann6 = energy["annual_6_market"]
    ann_view = ann6[(ann6["Year"] >= yr_range[0]) & (ann6["Year"] <= yr_range[1])].round(3)
    st.dataframe(ann_view, width="stretch", hide_index=True)
    _download_csv_button(ann_view, "annual_energy_disruptions_filtered.csv", "Download Annual Energy CSV", "dl_ann_e")


# ─────────────────────────────────────────────────────────────────────────────
# C. SYNCHRONISATION ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
def render_lead_lag_page(data: dict[str, Any]) -> None:
    st.markdown('<div class="gsr-section-title">Synchronisation Analysis — Co-occurrence & Lagged Associations</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="gsr-warning">
            <strong>Methodological Caution:</strong> Contemporaneous and lagged correlations measure
            <em>statistical association only</em>. Lead-lag co-movement does <strong>not</strong>
            establish economic causation or structural spillover direction.
        </div>
        """,
        unsafe_allow_html=True,
    )
    energy = data["energy"]
    scope = st.radio(
        "Correlation sample scope (chronological split — zero leakage)",
        options=[
            "Training Split Only (1984-02 to 2018-04, n=411)",
            "Held-out Testing Split Only (2018-05 to 2026-11, n=103)",
            "Full Common Sample (Exploratory, n=514)",
        ],
        horizontal=True,
    )
    if scope.startswith("Training"):
        ll_df = energy["lead_lag_train"]
        dl_name = "lead_lag_train.csv"
    elif scope.startswith("Held-out"):
        ll_df = energy["lead_lag_test"]
        dl_name = "lead_lag_test.csv"
    else:
        ll_df = energy["lead_lag_full"]
        dl_name = "cross_market_lead_lag_full.csv"

    c_lag, c_met = st.columns(2)
    with c_lag:
        lag = st.slider("Source market lag (months, t − lag → t)", 0, 3, 1)
    with c_met:
        metric = st.selectbox("Association metric", ["Pearson_r", "Spearman_rho"])

    c1, c2 = st.columns([1.05, 1.0])
    with c1:
        st.plotly_chart(plot_lead_lag_bar(ll_df, lag=lag, metric=metric), width="stretch")
    with c2:
        st.plotly_chart(plot_jaccard_heatmap(energy["jaccard_matrix"]), width="stretch")

    st.markdown(f"**Strongest Lead-Lag Relationships — Lag {lag} Month(s) ({scope})**")
    st.caption(
        "Direction: `Source_Market` at month `t − lag` paired with `Target_Market` at month `t`. "
        "Sorted by |correlation| descending. Statistical association does NOT imply causality."
    )
    top_ll = (
        ll_df[ll_df["Lag_Months"] == lag]
        .assign(_abs=lambda d: d[metric].abs())
        .sort_values("_abs", ascending=False)
        .drop(columns=["_abs"])
        .head(12)
    )
    st.dataframe(
        top_ll[["Source_Market", "Target_Market", "Lag_Months", "Observations", "Pearson_r", "Spearman_rho", "Sample_Scope"]].round(4),
        width="stretch",
        hide_index=True,
    )

    st.markdown("**Pairwise Conditional Shock Co-occurrence Rate (%)**")
    st.caption("Row = conditioning shock market; Column = co-shocked market.")
    st.dataframe(energy["co_occurrence_rate_pct"].round(2), width="stretch")
    _download_csv_button(ll_df, dl_name, f"Download {dl_name}", "dl_ll")

    st.markdown('<div class="gsr-section-title">Historical Event Identification (≥ 3 Markets Simultaneously in Disruption)</div>', unsafe_allow_html=True)
    maj_df = energy["major_events"]
    st.caption(
        f"Identified **{len(maj_df)}** historical months (out of 514 common months) where 3 or more of the 6 energy benchmarks simultaneously exceeded their training-only 95th-percentile threshold."
    )
    st.dataframe(maj_df, width="stretch", hide_index=True)
    _download_csv_button(
        maj_df,
        "major_synchronised_disruption_events.csv",
        "Download Historical Events CSV",
        "dl_maj_events",
    )

    st.markdown('<div class="gsr-section-title">Oil, Gas & Coal Family-Level Annual Shock Reconstruction (2000–2024)</div>', unsafe_allow_html=True)
    st.caption(
        "Three-family annual aggregation (Oil = Brent; Natural Gas = US, Europe & Japan LNG; Coal = Australia & South Africa) "
        "used to construct the strictly lagged (`t−1`) Family_Aware Ridge features."
    )
    ann3 = energy["annual_3_family"]
    ann3_view = ann3[(ann3["Year"] >= 2000) & (ann3["Year"] <= 2024)]
    st.dataframe(ann3_view, width="stretch", hide_index=True)
    _download_csv_button(
        ann3_view,
        "annual_family_synchronisation_2000_2024.csv",
        "Download Family-Level Annual Shocks CSV",
        "dl_ann3",
    )


# ─────────────────────────────────────────────────────────────────────────────
# D. FIVE-COUNTRY RISK ANALYSIS
# ─────────────────────────────────────────────────────────────────────────────
def render_country_sector_page(data: dict[str, Any]) -> None:
    st.markdown('<div class="gsr-section-title">Five-Country Risk & Sector Vulnerability Analysis</div>', unsafe_allow_html=True)
    v2 = data.get("five_country", {})
    if not v2.get("available"):
        st.error("Five-country datasets not found under `GSR_Data/processed/five_country/`. Run `python -m src.five_country_pipeline`.")
        return

    wide_df = v2["wide"]
    summary_meta = v2.get("summary_meta", {})
    coverage = summary_meta.get("coverage", {})

    st.markdown(
        """
        <div class="gsr-callout">
            <strong>Three-Tier Country &amp; Sectoral Scope:</strong><br/>
            1) <span class="badge-orig">IND, JPN, ZAF</span> — Original v1 experimentally validated core (69 rows, Agriculture &amp; Manufacturing).<br/>
            2) <span class="badge-new">USA, CHN</span> — Expanded five-country dataset integration (2000–2024 World Bank WDI).<br/>
            3) <strong>Validation Status:</strong> <code>USA</code> is evaluated in the v2 4-country experiment (92 rows); <code>CHN</code> is evaluated in v2 Agriculture-only (115 rows), while <code>CHN Manufacturing</code> (<code>NV.IND.MANF.KN</code>), <code>Transportation</code> (<code>NV.SRV.TRAN.KN</code>), and <code>International Trade</code> are <strong>not experimentally validated</strong>.
        </div>
        """,
        unsafe_allow_html=True,
    )

    country_pick = st.selectbox(
        "Select Country to Inspect",
        options=["IND", "JPN", "ZAF", "USA", "CHN"],
        format_func=lambda c: (
            f"{FIVE_COUNTRIES[c]} ({c}) — {'Original v1 Core' if c in ORIG_COUNTRIES else 'New v2 Expansion'}"
        ),
        key="fc_country_select",
    )

    is_orig = country_pick in ORIG_COUNTRIES
    c_wide = wide_df[wide_df["Country"] == country_pick].sort_values("Year")
    avg_dep = float(c_wide["Energy_Dependency"].dropna().mean())
    avg_ag = float(c_wide["Agriculture_Growth"].dropna().mean())
    mfg_valid = c_wide["Manufacturing_Growth"].dropna()
    avg_mfg_str = f"{mfg_valid.mean():.2f}%" if not mfg_valid.empty else "Unavailable (0 yrs)"
    avg_gdp = float(c_wide["GDP_Growth"].dropna().mean()) if "GDP_Growth" in c_wide else np.nan

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_card(
            "Country Status",
            "Original v1" if is_orig else "New v2",
            "Net Importer" if avg_dep >= 0 else "Net Exporter",
        )
    with k2:
        render_kpi_card(
            "Avg Net Energy Imports",
            f"{avg_dep:.1f}%",
            f"{int(c_wide['Energy_Dependency'].notna().sum())}/25 yrs (2000–2024)",
        )
    with k3:
        render_kpi_card(
            "Avg Agriculture Growth",
            f"{avg_ag:.2f}%",
            f"{int(c_wide['Agriculture'].notna().sum())}/25 yrs level data",
        )
    with k4:
        render_kpi_card(
            "Avg Manufacturing Growth",
            avg_mfg_str,
            f"{int(c_wide['Manufacturing'].notna().sum())}/25 yrs level data",
        )

    if country_pick == "CHN":
        st.warning(
            "World Bank indicator `NV.IND.MANF.KN` (Manufacturing value added, constant LCU) has **0 observations for China** "
            "(2000–2024), and `NV.IND.MANF.KD.ZG` also returned 0 observations. Missing values are NOT fabricated. "
            "China is included in the **5-country Agriculture evaluation**, while multi-sector comparable evaluation covers `IND, JPN, USA, ZAF`."
        )

    # Cross-country comparison charts highlighting the selected country
    c_left, c_right = st.columns(2)
    with c_left:
        st.plotly_chart(
            plot_five_country_series(
                wide_df,
                "Energy_Dependency",
                "Five-Country Net Energy Import Dependency (% of Energy Use)",
                "% of Energy Use",
                highlight_country=country_pick,
            ),
            width="stretch",
        )
    with c_right:
        sector_view = st.radio(
            "Compare Sector Growth Across Countries",
            options=["Agriculture_Growth", "Manufacturing_Growth", "GDP_Growth"],
            format_func=lambda s: s.replace("_", " "),
            horizontal=True,
        )
        st.plotly_chart(
            plot_five_country_series(
                wide_df[wide_df["Year"] >= 2001],
                sector_view,
                f"Five-Country {sector_view.replace('_', ' ')} (% YoY)",
                "% YoY",
                highlight_country=country_pick,
            ),
            width="stretch",
        )

    st.markdown(f"**{FIVE_COUNTRIES[country_pick]} ({country_pick}) — Authentic World Bank Annual Table**")
    cols_show = [
        c for c in [
            "Country", "Year", "Energy_Dependency", "Agriculture_Growth",
            "Manufacturing_Growth", "GDP_Growth", "CPI_Inflation", "Energy_Use_Per_Capita",
        ] if c in c_wide.columns
    ]
    st.dataframe(c_wide[cols_show].round(3), width="stretch", hide_index=True)
    _download_csv_button(
        c_wide[cols_show],
        f"{country_pick}_world_bank_indicators.csv",
        f"Download {country_pick} Indicators CSV",
        "dl_fc_country",
    )

    if coverage:
        with st.expander("Indicator Coverage Audit Across All Five Countries"):
            cov_rows = []
            for ind_name, info in coverage.items():
                row = {"Indicator": ind_name, "WDI_Code": info["code"], "Status": info["status"]}
                for iso in ("IND", "JPN", "ZAF", "USA", "CHN"):
                    cinfo = info["per_country"].get(iso, {})
                    row[iso] = f"{cinfo.get('non_null_years', 0)}/25"
                cov_rows.append(row)
            st.dataframe(pd.DataFrame(cov_rows), width="stretch", hide_index=True)

    st.markdown('<div class="gsr-section-title">Sector Impact Integration: Monthly Shocks → Annual Sector Targets</div>', unsafe_allow_html=True)
    st.markdown(
        """
        - **Feature Construction (Zero Leakage):** Monthly binary shocks (computed using training-only 95th-percentile thresholds) are summed per calendar year into market-level counts (`Total_Market_Shocks`, `Months_With_2Plus_Shocks`, `Average_Markets_Shocked`) and 3-family counts (`Oil`, `Natural Gas incl. LNG`, `Coal`), then **lagged by one year (`t − 1`)** before joining to year `t` country sector growth (`YoY %` in constant local currency).
        - **Evaluated Sector Results:** `Agriculture` and `Manufacturing` are trained and evaluated via chronological `Ridge(alpha=1.0)` pipelines (`2002–2017` train → `2018–2024` test).
        - **Transportation (`NV.SRV.TRAN.KN`) Limitation:** Returned **0/125 observations** across all five countries in World Bank WDI; preserved transparently as unavailable and excluded from model training.
        """
    )


# ─────────────────────────────────────────────────────────────────────────────
# E. AI MODEL LABORATORY
# ─────────────────────────────────────────────────────────────────────────────
def render_prediction_lab_page(data: dict[str, Any]) -> None:
    st.markdown(
        """
        <div class="gsr-hero">
            <h1>AI Model Laboratory</h1>
            <p>
                Explore predictions produced directly by trained <code>Ridge(alpha=1.0)</code> pipelines across the
                original three-country core and the five-country expansion. Unsupported country-sector pairs
                are reported transparently rather than fabricated.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    mod = data["modelling"]
    v2 = data.get("five_country", {})
    holdout_bundle = data["holdout_bundle"]
    full_bundle = data["full_bundle"]
    inputs_2025 = data["inputs_2025"]
    estimates_2025 = data["estimates_2025"]
    model_names_orig = list(ORIGINAL_MODEL_SPECS.keys())
    model_names_ext = list(EXTENSION_MODEL_SPECS.keys())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        version_choice = st.selectbox(
            "Experiment Track",
            options=[
                "v1 Original (IND, JPN, ZAF)",
                "v2 Comparable 4-Country (IND, JPN, USA, ZAF)",
                "v2 Five-Country Agriculture (All 5 Countries)",
            ],
            key="lab_version",
        )
    with c2:
        if version_choice.startswith("v1"):
            country_opts = ["ALL", "IND", "JPN", "ZAF"]
        elif "Comparable" in version_choice:
            country_opts = ["ALL", "IND", "JPN", "USA", "ZAF", "CHN"]
        else:
            country_opts = ["ALL", "IND", "JPN", "ZAF", "USA", "CHN"]

        country_choice = st.selectbox(
            "Country",
            options=country_opts,
            format_func=lambda c: "All Validated Countries" if c == "ALL" else f"{FIVE_COUNTRIES[c]} ({c})",
            key="lab_country",
        )
    with c3:
        sector_opts = ["Agriculture"] if "Agriculture" in version_choice else ["Agriculture", "Manufacturing"]
        sector_choice = st.selectbox(
            "Sector (Validated Only)",
            options=sector_opts,
            key="lab_sector",
        )
    with c4:
        model_opts = (model_names_orig + model_names_ext) if version_choice.startswith("v1") else model_names_orig
        model_choice = st.selectbox(
            "Model Configuration",
            options=model_opts,
            format_func=lambda m: f"{m} (Orig)" if m in model_names_orig else f"{m} (Ext)",
            key="lab_model",
        )

    if version_choice.startswith("v1"):
        mode_opts = [
            "Historical Holdout (2018–2024)",
            "Expanding-Window Backtest (2013–2024)",
            "Rolling 10-Yr Backtest (2012–2024)",
            "2025 Out-of-Sample Estimate (Observed 2024 Inputs)",
            "Exploratory Scenario (User Assumptions — Not Validated)",
        ]
    else:
        mode_opts = ["Historical Holdout (2018–2024)"]

    mode = st.selectbox("Evaluation / Analysis Mode", options=mode_opts, key="lab_mode")

    # Guard unsupported China Manufacturing or CHN-under-4c-track cleanly
    if country_choice == "CHN" and sector_choice == "Manufacturing":
        st.error(
            "Unavailable Target Data: World Bank WDI indicator `NV.IND.MANF.KN` (Manufacturing constant LCU) "
            "has 0 observations for China (2000–2024). Select **Agriculture** under `v2 Five-Country Agriculture`, "
            "or choose `IND`, `JPN`, `ZAF`, or `USA` for Manufacturing."
        )
        return
    if country_choice == "CHN" and "Comparable" in version_choice and sector_choice == "Agriculture":
        st.info(
            "China is excluded from the 4-country comparable multi-sector panel (`IND, JPN, USA, ZAF`) due to missing Manufacturing data. "
            "Switch **Experiment Track** to `v2 Five-Country Agriculture (All 5 Countries)` to inspect China's Agriculture predictions."
        )
        return

    # ── v2 Five-Country Modes ────────────────────────────────────────────────
    if not version_choice.startswith("v1"):
        if not v2.get("available"):
            st.error("Five-country datasets not available.")
            return
        raw_df = (
            v2["ag_all5_preds"].copy()
            if "Agriculture" in version_choice
            else v2["preds_4c"].copy()
        )
        sec_df = raw_df[raw_df["Sector"] == sector_choice].copy()
        if country_choice != "ALL":
            sec_df = sec_df[sec_df["Country"] == country_choice].copy()
        sel_df = sec_df[sec_df["Model"] == model_choice].sort_values(["Country", "Year"])

        if sel_df.empty:
            st.warning("No records match the selected country/sector filter.")
            return

        metrics = compute_subset_metrics(sel_df)
        train_n_v2 = 80 if "Agriculture" in version_choice else 64
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Evaluated Records", f"{metrics['n']} (Train {train_n_v2})", f"{version_choice}")
        with k2:
            render_kpi_card("MAE (Avg Error)", f"{metrics['MAE']:.3f} pp", f"Model: {model_choice}")
        with k3:
            render_kpi_card("RMSE (Outlier-Sensitive)", f"{metrics['RMSE']:.3f} pp", f"Mean Err: {metrics['Mean_Error']:+.3f}")
        with k4:
            r2_str = f"{metrics['R2']:.3f}" if metrics["R2"] is not None else "N/A"
            render_kpi_card("R²", r2_str, metrics["R2_Note"])
        _render_reliability_guide(train_n=train_n_v2, test_n=metrics["n"])

        st.plotly_chart(
            plot_actual_vs_predicted_simple(
                sel_df,
                title=f"{model_choice} — {sector_choice} ({country_choice}): Actual vs Predicted (2018–2024)",
                y_label=f"{sector_choice} Growth (% YoY)",
            ),
            width="stretch",
        )
        st.dataframe(
            sel_df[["Country", "Year", "Sector", "Model", "Actual_Growth", "Predicted_Growth", "Error", "Absolute_Error"]].round(4),
            width="stretch",
            hide_index=True,
        )

        cmp_rows = []
        for m in model_names_orig:
            mm = compute_subset_metrics(sec_df[sec_df["Model"] == m])
            cmp_rows.append({"Model": m, "n": mm["n"], "MAE": mm["MAE"], "RMSE": mm["RMSE"], "R2": mm["R2"]})
        cmp_df = pd.DataFrame(cmp_rows)
        st.plotly_chart(
            plot_model_metric_comparison(cmp_df, metric="MAE", title=f"Identical-Sample 4-Model MAE — {sector_choice} ({country_choice})"),
            width="stretch",
        )
        st.dataframe(cmp_df.round(4), width="stretch", hide_index=True)
        return

    # ── v1 Original Modes ────────────────────────────────────────────────────
    if mode in (
        "Historical Holdout (2018–2024)",
        "Expanding-Window Backtest (2013–2024)",
        "Rolling 10-Yr Backtest (2012–2024)",
    ):
        if mode == "Historical Holdout (2018–2024)":
            raw_df = mod["combined_predictions"].rename(
                columns={"Prediction_Error_Actual_Minus_Predicted": "Error"}
            ).copy()
            pred_label = "Historical Holdout Prediction (Trained 2002–2017)"
        elif mode == "Expanding-Window Backtest (2013–2024)":
            raw_df = mod["backtest_folds"].rename(columns={"Test_Year": "Year"}).copy()
            pred_label = "Expanding-Window 1-Year-Ahead Backtest"
        else:
            raw_df = mod["rolling_backtest_folds"].rename(columns={"Test_Year": "Year"}).copy()
            pred_label = "Rolling 10-Year 1-Year-Ahead Backtest"

        sec_df = raw_df[raw_df["Sector"] == sector_choice].copy()
        if country_choice != "ALL":
            sec_df = sec_df[sec_df["Country"] == country_choice].copy()
        sel_df = sec_df[sec_df["Model"] == model_choice].sort_values(["Country", "Year"])

        metrics = compute_subset_metrics(sel_df)
        train_n_v1 = 48 if country_choice == "ALL" else 16
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            render_kpi_card("Evaluated Records", f"{metrics['n']} (Train {train_n_v1})", pred_label)
        with k2:
            render_kpi_card("MAE (Avg Error)", f"{metrics['MAE']:.3f} pp", f"Model: {model_choice}")
        with k3:
            render_kpi_card("RMSE (Outlier-Sensitive)", f"{metrics['RMSE']:.3f} pp", f"Mean Err: {metrics['Mean_Error']:+.3f}")
        with k4:
            r2_str = f"{metrics['R2']:.3f}" if metrics["R2"] is not None else "N/A"
            render_kpi_card("R²", r2_str, metrics["R2_Note"])
        _render_reliability_guide(train_n=train_n_v1, test_n=metrics["n"])

        if "Uncalibrated_P10_Bound" in sel_df.columns:
            st.plotly_chart(
                plot_actual_vs_predicted(
                    sel_df.rename(columns={"Error": "Prediction_Error_Actual_Minus_Predicted"}),
                    model_choice,
                    sector_choice,
                ),
                width="stretch",
            )
        else:
            st.plotly_chart(
                plot_actual_vs_predicted_simple(
                    sel_df,
                    title=f"{pred_label} — {sector_choice} ({country_choice})",
                    y_label=f"{sector_choice} Growth (% YoY)",
                ),
                width="stretch",
            )

        display_cols = [
            c for c in ["Country", "Year", "Sector", "Model", "Actual_Growth", "Predicted_Growth", "Error", "Absolute_Error"]
            if c in sel_df.columns
        ]
        st.dataframe(sel_df[display_cols].round(4), width="stretch", hide_index=True)
        _download_csv_button(
            sel_df[display_cols],
            f"lab_{country_choice}_{sector_choice}_{model_choice}.csv",
            "Download Selected Predictions CSV",
            "dl_lab_hist",
        )

        st.markdown("**Original Four-Model Comparison on Identical Selection**")
        cmp_rows = []
        for m in model_names_orig:
            mm = compute_subset_metrics(sec_df[sec_df["Model"] == m])
            cmp_rows.append({"Model": m, "n": mm["n"], "MAE": mm["MAE"], "RMSE": mm["RMSE"], "Mean_Error": mm["Mean_Error"], "R2": mm["R2"]})
        cmp_df = pd.DataFrame(cmp_rows)
        st.plotly_chart(
            plot_model_metric_comparison(cmp_df, metric="MAE", title=f"Identical-Sample MAE — {sector_choice} ({country_choice})"),
            width="stretch",
        )
        st.dataframe(cmp_df.round(4), width="stretch", hide_index=True)

        st.markdown("**Standardized Ridge Coefficients (Holdout Fit: 2002–2017)**")
        st.dataframe(get_model_coefficients(holdout_bundle[(sector_choice, model_choice)]).round(4), width="stretch", hide_index=True)

    elif mode == "2025 Out-of-Sample Estimate (Observed 2024 Inputs)":
        st.markdown(
            """
            <div class="gsr-warning">
                <strong>Out-of-Sample Estimate (Not a Validated Forecast — No Actual 2025 Outcome Yet):</strong>
                Inputs come strictly from <em>observed 2024</em> World Bank WDI and CMO energy records (models trained <code>2002–2024</code>).
                Bounds shown are <strong>uncalibrated empirical residual intervals</strong> (training P10–P90).
            </div>
            """,
            unsafe_allow_html=True,
        )
        sub25 = estimates_2025[estimates_2025["Sector"] == sector_choice].copy()
        if country_choice != "ALL":
            sub25 = sub25[sub25["Country"] == country_choice].copy()
        sel25 = sub25[sub25["Model"] == model_choice].sort_values("Country")
        st.dataframe(
            sel25[["Country", "Country_Name", "Sector", "Model", "Predicted_Growth", "Uncalibrated_P10_Bound", "Uncalibrated_P90_Bound", "Estimate_Type"]].round(3),
            width="stretch",
            hide_index=True,
        )
        _download_csv_button(sub25, "observed_2024_to_2025_estimates.csv", "Download 2025 Estimates CSV", "dl_lab_25")

    else:
        st.markdown(
            """
            <div class="gsr-warning">
                <strong>Exploratory Scenario Only (User Assumptions — NOT a Validated Prediction):</strong>
                Actual future energy prices and macro outcomes are unknown. Adjust the prior-year inputs below
                to observe linear Ridge model sensitivity under explicit assumptions.
            </div>
            """,
            unsafe_allow_html=True,
        )
        scen_country = "IND" if country_choice == "ALL" else country_choice
        entry = full_bundle[(sector_choice, model_choice)]
        default_row = inputs_2025[inputs_2025["Country"] == scen_country]
        defaults = default_row.iloc[0].to_dict() if not default_row.empty else {}

        scenario_inputs: dict[str, float] = {}
        cols = st.columns(2)
        for idx, feat in enumerate(entry["numeric_features"]):
            def_val = float(defaults.get(feat, 0.0))
            with cols[idx % 2]:
                scenario_inputs[feat] = st.number_input(
                    label=feat,
                    value=round(def_val, 3),
                    step=0.5,
                    format="%.3f",
                    key=f"scen_{model_choice}_{sector_choice}_{scen_country}_{feat}",
                )

        result = predict_custom_scenario(entry, scen_country, scenario_inputs, target_year_label=2026)
        k1, k2, k3 = st.columns(3)
        with k1:
            render_kpi_card("Exploratory Estimate", f"{result['Predicted_Growth']:.2f}%", f"{ORIG_COUNTRIES[scen_country]} · {sector_choice}")
        with k2:
            render_kpi_card("Uncalibrated P10–P90", f"[{result['Uncalibrated_P10_Bound']:.2f}%, {result['Uncalibrated_P90_Bound']:.2f}%]", "Training residual spread only")
        with k3:
            render_kpi_card("Training Sample", f"{entry['train_period']}", f"n = {entry['train_rows']} rows · alpha = {entry['alpha']}")


# ─────────────────────────────────────────────────────────────────────────────
# F. HISTORICAL VERIFICATION & REPRODUCIBILITY
# ─────────────────────────────────────────────────────────────────────────────
def render_reproducibility_page(data: dict[str, Any]) -> None:
    st.markdown('<div class="gsr-section-title">Historical Verification & Original Reproducibility Audit</div>', unsafe_allow_html=True)
    mod = data["modelling"]
    v2 = data.get("five_country", {})

    tab_v1, tab_v2, tab_bt = st.tabs(
        [
            "v1 Original 3-Country Audit (n=42)",
            "v2 Five-Country Expansion Results",
            "Expanding & Rolling Backtests",
        ]
    )

    with tab_v1:
        st.caption(
            "Exact reconstruction of Steps 64 and 82/83 Ridge(alpha=1.0) pipelines. Train 2002–2017 (48 rows/sector) → Test 2018–2024 (21 rows/sector)."
        )
        ev_cmp = mod["evidence_overall_comparison"]
        sec_cmp = mod["evidence_sector_comparison"]

        metric = st.radio("Metric view", ["MAE", "RMSE"], horizontal=True, key="repro_metric")
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(
                plot_model_metric_comparison(mod["original_overall"], metric=metric, title=f"v1 Original 4 Models — Overall {metric} (n = 42)"),
                width="stretch",
            )
        with c2:
            st.plotly_chart(plot_sector_model_comparison(mod["original_sector"], metric=metric), width="stretch")

        st.markdown("**Recomputed Metrics vs Saved Original Evidence CSVs**")
        st.dataframe(
            ev_cmp[["Model", "Test_Observations", "MAE", "Saved_Evidence_MAE", "MAE_Diff_Recomputed_Minus_Saved", "RMSE", "Saved_Evidence_RMSE", "Mean_Error", "R2"]].round(6),
            width="stretch",
            hide_index=True,
        )
        st.markdown("**Sector-Level Recomputed vs Saved Evidence**")
        st.dataframe(
            sec_cmp[["Sector", "Model", "MAE", "Saved_Evidence_MAE", "MAE_Diff_Recomputed_Minus_Saved", "RMSE", "Saved_Evidence_RMSE", "R2"]].round(6),
            width="stretch",
            hide_index=True,
        )
        st.markdown("**Paired Model Comparisons (Positive ΔMAE = Candidate Improves Over Reference)**")
        st.dataframe(mod["original_paired"].round(4), width="stretch", hide_index=True)
        _download_csv_button(
            mod["original_predictions"],
            "original_models_row_level_predictions.csv",
            "Download v1 Row-Level Predictions CSV",
            "dl_repro_preds",
        )

    with tab_v2:
        if not v2.get("available"):
            st.info("v2 five-country results not found.")
        else:
            st.markdown("**v2 Comparable Multi-Sector Holdout (`IND, JPN, USA, ZAF`, 2018–2024, n = 56)**")
            st.plotly_chart(
                plot_model_metric_comparison(v2["overall_4c"], metric="MAE", title="v2 Comparable 4-Country Holdout MAE (n = 56)"),
                width="stretch",
            )
            st.dataframe(v2["overall_4c"].round(5), width="stretch", hide_index=True)
            st.markdown("**v2 Sector-Level Performance (`IND, JPN, USA, ZAF`, n = 28 per sector)**")
            st.dataframe(v2["sector_4c"].round(5), width="stretch", hide_index=True)
            st.markdown("**v2 All-5-Country Agriculture-Only Evaluation (`CHN, IND, JPN, USA, ZAF`, n = 35)**")
            st.dataframe(v2["ag_all5_perf"].round(5), width="stretch", hide_index=True)
            _download_csv_button(v2["preds_4c"], "five_country_holdout_predictions.csv", "Download v2 Holdout Predictions CSV", "dl_v2_preds")

    with tab_bt:
        st.markdown("**Expanding-Window Backtest (2013–2024, n = 72) & Rolling 10-Yr Backtest (2012–2024, n = 78)**")
        bt_sum = mod["backtest_summary"]
        bt_folds = mod["backtest_folds"]
        picked = st.multiselect(
            "Models to plot in yearly expanding backtest trajectory",
            options=bt_sum["Model"].tolist(),
            default=["Baseline", "Exposure_Aware", "Synchronisation_Aware", "Family_Aware"],
        )
        if picked:
            st.plotly_chart(plot_backtest_trajectory(bt_folds, picked), width="stretch")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Expanding-Window Summary (n = 72)**")
            st.dataframe(bt_sum.round(4), width="stretch", hide_index=True)
        with c2:
            st.markdown("**Rolling 10-Year Window Summary (n = 78)**")
            st.dataframe(mod["rolling_backtest_summary"].round(4), width="stretch", hide_index=True)


# ─────────────────────────────────────────────────────────────────────────────
# G. UNCERTAINTY ANALYSIS & SENSITIVITY
# ─────────────────────────────────────────────────────────────────────────────
def render_extensions_page(data: dict[str, Any]) -> None:
    st.markdown('<div class="gsr-section-title">Uncertainty Analysis, Sensitivity & Controlled Extensions</div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="gsr-warning">
            <strong>Uncertainty Disclaimer:</strong> Shaded prediction bands represent
            <strong>uncalibrated empirical residual intervals</strong> (training P10–P90 residuals)
            and must <strong>not</strong> be interpreted as calibrated 80% confidence probabilities.
            Models prefixed with <code>Ext_</code> belong to a separate controlled extension track.
        </div>
        """,
        unsafe_allow_html=True,
    )

    mod = data["modelling"]
    energy = data["energy"]

    # Empirical residual hit rates
    st.markdown("**Empirical Holdout Band Coverage & Error Comparison (2018–2024, n = 42)**")
    comb_df = mod["combined_overall"].copy()
    comb_df["Empirical_Band_Coverage_Pct"] = (comb_df["Empirical_80pct_Band_Hit_Rate"] * 100.0).round(1)
    st.dataframe(
        comb_df[["Track", "Model", "MAE", "RMSE", "Mean_Error", "R2", "Empirical_Band_Coverage_Pct"]].round(4),
        width="stretch",
        hide_index=True,
    )

    st.plotly_chart(
        plot_model_metric_comparison(mod["combined_overall"], metric="MAE", title="Original + Controlled Extensions — Overall Holdout MAE (n = 42)"),
        width="stretch",
    )

    # Coal-exclusion sensitivity (6-market vs 5-market without South African coal)
    st.markdown('<div class="gsr-section-title">Energy-Benchmark Sensitivity: 6-Market vs 5-Market (Excl. South African Coal)</div>', unsafe_allow_html=True)
    flags = energy["shock_flags"]
    market_cols = list(ENERGY_MARKETS.values())
    score_6 = flags[market_cols].sum(axis=1)
    score_5 = flags[[c for c in market_cols if c != "Coal, South African **"]].sum(axis=1)
    sens_df = pd.DataFrame(
        [
            {
                "Configuration": "Full 6-Market Score",
                "Months_3Plus_Shocks": int((score_6 >= 3).sum()),
                "Mean_Normalised_Ratio": round(float((score_6 / 6.0).mean()), 4),
            },
            {
                "Configuration": "Reduced 5-Market (Excl. South African Coal)",
                "Months_3Plus_Shocks": int((score_5 >= 3).sum()),
                "Mean_Normalised_Ratio": round(float((score_5 / 5.0).mean()), 4),
            },
        ]
    )
    st.dataframe(sens_df, width="stretch", hide_index=True)

    c1, c2 = st.columns(2)
    with c1:
        ext_m = st.selectbox("Inspect Holdout Residual Band (Model)", list(mod["combined_overall"]["Model"]))
    with c2:
        ext_s = st.selectbox("Sector", ["Agriculture", "Manufacturing"], key="ext_s")
    st.plotly_chart(plot_actual_vs_predicted(mod["combined_predictions"], ext_m, ext_s), width="stretch")

    st.markdown('<div class="gsr-section-title">Recorded Scientific & Statistical Limitations</div>', unsafe_allow_html=True)
    st.markdown(
        """
        - **Selected energy markets:** Analysis covers six specific energy benchmarks (Brent crude, US/European natural gas, Australian/South African coal, Japan LNG) and common complete history from February 1984 onward (514 months).
        - **Three-country original economic experiment:** Original v1 validation covers `IND, JPN, ZAF` only (`69` annual rows, `2002–2024`: `48` train / `21` test per sector).
        - **Two experimentally evaluated sectors:** Only `Agriculture` and `Manufacturing` are trained and evaluated. `Transportation` (`0/125` in World Bank WDI) and `International Trade` are proposed future framework expansions, not validated prediction capabilities.
        - **Historical dataset availability & limited annual observations:** `China Manufacturing` (`NV.IND.MANF.KN`) has `0` observations in WDI, limiting full 5-country comparable validation to Agriculture-only (`115` rows) or 4-country multi-sector (`92` rows).
        - **Model performance & non-causation:** Simpler `Baseline` Ridge regression outperformed `Exposure_Aware`, `Synchronisation_Aware`, and `Family_Aware` overall in both v1 and v2. Predictions are statistical estimates, not guaranteed outcomes, and correlations do not prove causation.
        """
    )


# ─────────────────────────────────────────────────────────────────────────────
# H. RESEARCH EVIDENCE & DOWNLOADS
# ─────────────────────────────────────────────────────────────────────────────
_EVIDENCE_DESCRIPTIONS: dict[str, tuple[str, str, str]] = {
    "training_only_thresholds.csv": ("Energy Shocks", "v1 & v2", "95th-percentile monthly shock thresholds fitted strictly on the 80% training split."),
    "six_market_shock_distribution.csv": ("Energy Shocks", "v1 Core", "Distribution of months by number of simultaneously disrupted benchmarks (0–6)."),
    "shock_jaccard_similarity_matrix.csv": ("Synchronisation", "v1 & v2", "Pairwise Jaccard similarity across monthly shock flags for the six energy markets."),
    "cross_market_lead_lag_train.csv": ("Synchronisation", "Training Split", "Non-causal lagged Pearson & Spearman correlations (0–3 months) on the training split."),
    "lead_lag_train.csv": ("Synchronisation", "Training Split (n=411)", "Chronological training-split cross-market lead-lag correlations (lags 0–3, Feb 1984–Apr 2018)."),
    "lead_lag_test.csv": ("Synchronisation", "Testing Split (n=103)", "Held-out chronological testing-split cross-market lead-lag correlations (lags 0–3, May 2018–Nov 2026)."),
    "cross_market_lead_lag_full.csv": ("Synchronisation", "Exploratory", "Non-causal lagged Pearson & Spearman correlations across all 514 common months."),
    "major_synchronised_disruption_events.csv": ("Energy Shocks", "Historical Events", "All 22 historical months with >= 3 energy benchmarks simultaneously in disruption."),
    "historical_monthly_disruption_events.csv": ("Energy Shocks", "Historical Events", "Historical monthly disruption events (>= 3 markets) with GSR %, markets, and affected families."),
    "monthly_gsr_scores.csv": ("Energy Shocks", "Monthly GSR (n=514)", "Monthly Six-Market GSR = (Markets_In_Disruption / 6) * 100 and Four-Bucket GSR across 514 months."),
    "monthly_energy_family_scores.csv": ("Energy Shocks", "Monthly Families (n=514)", "Monthly Oil (/1), Natural Gas (/3), and Coal (/2) family synchronisation scores."),
    "monthly_family_scores.csv": ("Energy Shocks", "Monthly Families (n=514)", "Monthly Oil (/1), Natural Gas (/3), and Coal (/2) family synchronisation scores."),
    "monthly_gsr_outlook_metrics.csv": ("Monthly Outlook", "Test (n=103)", "Chronological 1-month-ahead Ridge AR(3)+Volatility MAE/RMSE vs Persistence & Mean baselines."),
    "monthly_gsr_outlook_series.csv": ("Monthly Outlook", "Test (n=103)", "Out-of-sample actual vs 1-month-ahead predicted Monthly GSR with uncalibrated P10–P90 spread."),
    "historical_monthly_events.csv": ("Energy Shocks", "Historical Events", "Historical monthly disruption events (>= 3 markets) with GSR %, markets, and affected families."),
    "multisector_shock_associations.csv": ("Multi-Sector", "5 Sectors x 5 Countries", "Descriptive lag-1 energy shock associations across Agriculture, Manufacturing, Transportation, Electricity & Energy, and ICT."),
    "DATA_SOURCE_REGISTER.csv": ("Governance", "v3.0 Audit", "Complete institutional source register with URLs, indicator codes, units, coverage, and licensing."),
    "DATA_COVERAGE_REPORT.csv": ("Governance", "v3.0 Audit", "Country-by-indicator available years, missing years, and % coverage across 5 countries & 5 sectors."),
    "country_exposure_summary.csv": ("Country Analysis", "v1 Core", "Net importer vs net exporter exposure summary for IND, JPN, and ZAF."),
    "original_models_overall_vs_saved_evidence.csv": ("v1 Audit", "v1 Original", "Recomputed overall MAE/RMSE/Mean Error vs saved original notebook evidence (n=42)."),
    "original_models_sector_vs_saved_evidence.csv": ("v1 Audit", "v1 Original", "Recomputed Agriculture & Manufacturing MAE/RMSE vs saved notebook evidence (n=21 each)."),
    "original_models_paired_comparisons.csv": ("v1 Audit", "v1 Original", "Matched-observation ΔMAE win/loss rates across the four original Ridge models."),
    "original_models_row_level_predictions.csv": ("v1 Audit", "v1 Original", "Complete recomputed 2018–2024 row-level actual vs predicted values & uncalibrated bounds."),
    "model_comparison_all_models.csv": ("Model Comparison", "v1 + Extensions", "Holdout MAE, RMSE, R², and empirical residual hit rates across original and extension models."),
    "actual_vs_predicted_all_models.csv": ("Predictions", "v1 + Extensions", "Full 2018–2024 holdout actual vs predicted records for all seven v1-track Ridge models."),
    "extension_models_overall.csv": ("Extensions", "Controlled Ext", "Overall holdout metrics for volatility, persistence, and 4-bucket co-occurrence extensions."),
    "extension_models_sector.csv": ("Extensions", "Controlled Ext", "Sector-level holdout metrics for the three controlled extension models."),
    "extension_models_paired_comparisons.csv": ("Extensions", "Controlled Ext", "Paired MAE comparison of each controlled extension against Baseline."),
    "expanding_window_backtest_summary.csv": ("Backtesting", "2013–2024 (n=72)", "Chronological expanding-window 1-year-ahead backtest summary across models."),
    "expanding_window_backtest_predictions.csv": ("Backtesting", "2013–2024 (n=72)", "Year-by-year expanding-window actual vs predicted observations."),
    "rolling_window_backtest_summary.csv": ("Backtesting", "2012–2024 (n=78)", "Chronological 10-year rolling-window 1-year-ahead backtest summary."),
    "rolling_window_backtest_predictions.csv": ("Backtesting", "2012–2024 (n=78)", "Year-by-year rolling 10-year backtest actual vs predicted observations."),
    "observed_2024_to_2025_estimates.csv": ("Estimates", "v1 Out-of-Sample", "2025 growth estimates computed from authentic observed 2024 inputs (no actual 2025 data yet)."),
    "energy_prices_clean.csv": ("Processed Data", "World Bank CMO", "Cleaned 72-column monthly commodity price dataset (803 rows, Jan 1960–Nov 2026)."),
    "monthly_energy_shocks_and_gsr.csv": ("Processed Data", "Monthly GSR", "Monthly shock flags, Six-Market GSR, Four-Bucket GSR, and Three-Family indicators."),
    "annual_energy_disruptions_reconstructed.csv": ("Processed Data", "Annual Features", "Annual six-market shock counts, multi-shock months, and persistence metrics."),
    "annual_family_synchronisation_reconstructed.csv": ("Processed Data", "Annual Features", "Annual Oil, Gas (incl. LNG), and Coal family shock-month counts."),
    "gsr_integrated_panel_reconstructed.csv": ("Processed Data", "v1 Panel (n=69)", "Leakage-safe lagged (t−1) annual country-sector modelling panel for IND, JPN, ZAF."),
    "world_bank_indicators_wide.csv": ("Processed Data", "v1 WDI", "Authentic World Bank WDI levels for IND, JPN, ZAF (2000–2024)."),
    "world_bank_indicator_metadata.csv": ("Metadata", "v1 WDI", "Official indicator codes, definitions, units, and coverage for v1."),
    "five_country_overall_performance.csv": ("v2 Expansion", "4c Multi-Sector", "v2 holdout MAE/RMSE/R² across IND, JPN, USA, ZAF (n=56)."),
    "five_country_sector_performance.csv": ("v2 Expansion", "4c Multi-Sector", "v2 Agriculture & Manufacturing holdout MAE/RMSE across IND, JPN, USA, ZAF (n=28 each)."),
    "five_country_predictions.csv": ("v2 Expansion", "4c Multi-Sector", "v2 2018–2024 actual vs predicted records for IND, JPN, USA, ZAF."),
    "five_country_agriculture_all5_performance.csv": ("v2 Expansion", "5c Agriculture", "v2 Agriculture-only holdout evaluation across all 5 countries incl. CHN (n=35)."),
    "five_country_agriculture_all5_predictions.csv": ("v2 Expansion", "5c Agriculture", "v2 Agriculture-only 2018–2024 predictions across CHN, IND, JPN, USA, ZAF."),
    "five_country_summary.csv": ("v2 Expansion", "Summary", "Country exposure and average sector growth summary for IND, JPN, USA, ZAF."),
    "five_country_model_panel.csv": ("Processed Data", "v2 Panel (n=92)", "Comparable 4-country lagged annual panel (IND, JPN, USA, ZAF; 2002–2024)."),
    "five_country_agriculture_all5_panel.csv": ("Processed Data", "v2 Panel (n=115)", "5-country Agriculture-only lagged annual panel including China (2002–2024)."),
    "five_country_indicators_wide.csv": ("Processed Data", "v2 WDI", "Authentic World Bank WDI levels for IND, JPN, ZAF, USA, CHN (2000–2024)."),
    "five_country_indicator_metadata.csv": ("Metadata", "v2 WDI", "Official WDI source URLs, definitions, units, and per-country coverage."),
}


def render_evidence_page(data: dict[str, Any]) -> None:
    st.markdown('<div class="gsr-section-title">Research Evidence, Metadata & Exportable Reports</div>', unsafe_allow_html=True)
    v2 = data.get("five_country", {})

    tab_meta, tab_reports, tab_charts, tab_exports = st.tabs(
        ["Dataset Sources & Metadata", "Research Reports", "Static Charts", "Downloadable CSVs"]
    )

    with tab_meta:
        v1_meta_path = PROCESSED_DATA_DIR / "world_bank_indicator_metadata.csv"
        if v1_meta_path.exists():
            st.markdown("**Original v1 Indicator Metadata (`IND, JPN, ZAF`)**")
            st.dataframe(pd.read_csv(v1_meta_path), width="stretch", hide_index=True)
        if v2.get("available"):
            st.markdown("**v2 Five-Country Expansion Indicator Metadata (`IND, JPN, ZAF, CHN, USA`)**")
            st.dataframe(v2["metadata"], width="stretch", hide_index=True)
            _download_csv_button(
                v2["metadata"],
                "five_country_indicator_metadata.csv",
                "Download Five-Country Metadata CSV",
                "dl_v2_meta",
            )

    with tab_reports:
        report_map = {
            "Data Preparation Report (v1)": OUTPUTS_DIR / "data_preparation_report.md",
            "Data Processing Documentation (v3.0)": OUTPUTS_DIR / "DATA_PROCESSING_DOCUMENTATION.md",
            "Five-Country Data Quality Report (v2)": FIVE_COUNTRY_OUT_DIR / "five_country_data_quality_report.md",
            "Model Evaluation Report": OUTPUTS_DIR / "model_evaluation_report.md",
            "Feature Documentation": OUTPUTS_DIR / "feature_documentation.md",
            "Final Model Execution Report": OUTPUTS_DIR / "final_model_execution_report.md",
        }
        chosen = st.selectbox("Select Research Document", options=list(report_map.keys()))
        rpath = report_map[chosen]
        if rpath.exists():
            st.markdown(rpath.read_text(encoding="utf-8"))
        else:
            st.info(f"{chosen} not generated yet.")

    with tab_charts:
        charts_dir = OUTPUTS_DIR / "charts"
        if charts_dir.exists():
            pngs = sorted(charts_dir.glob("*.png"))
            for p in pngs:
                st.markdown(f"**{p.name}**")
                st.image(str(p))
        else:
            st.info("No PNG charts found.")

    with tab_exports:
        st.caption(
            "Every downloadable file below is a genuine processed dataset or experimental output. "
            "Original saved evidence files in `02_experimental_evidence/` remain untouched."
        )
        export_files = []
        if EVIDENCE_EXPORTS_DIR.exists():
            export_files.extend(sorted(EVIDENCE_EXPORTS_DIR.glob("*.csv")))
        for fname in (
            "energy_prices_clean.csv",
            "monthly_energy_shocks_and_gsr.csv",
            "annual_energy_disruptions_reconstructed.csv",
            "annual_family_synchronisation_reconstructed.csv",
            "gsr_integrated_panel_reconstructed.csv",
            "world_bank_indicators_wide.csv",
            "world_bank_indicator_metadata.csv",
        ):
            p = PROCESSED_DATA_DIR / fname
            if p.exists():
                export_files.append(p)
        if FIVE_COUNTRY_OUT_DIR.exists():
            export_files.extend(sorted(FIVE_COUNTRY_OUT_DIR.glob("*.csv")))
        if FIVE_COUNTRY_PROCESSED_DIR.exists():
            for fname in (
                "five_country_model_panel.csv",
                "five_country_agriculture_all5_panel.csv",
                "five_country_indicators_wide.csv",
                "five_country_indicator_metadata.csv",
            ):
                p = FIVE_COUNTRY_PROCESSED_DIR / fname
                if p.exists():
                    export_files.append(p)

        cat_filter = st.selectbox(
            "Filter Evidence Category",
            options=["All Categories", "Governance", "Multi-Sector", "Monthly Outlook", "v1 Audit", "Energy Shocks", "Synchronisation", "Model Comparison", "Predictions", "Backtesting", "Country Analysis", "v2 Expansion", "Processed Data", "Metadata"],
        )
        for f in export_files:
            cat, scope_lbl, desc = _EVIDENCE_DESCRIPTIONS.get(
                f.name, ("Evidence", "Generated", f"{f.parent.name}/{f.name}")
            )
            if cat_filter != "All Categories" and cat != cat_filter:
                continue
            col_a, col_b = st.columns([3.5, 1])
            with col_a:
                st.markdown(f"**{f.name}** · `{cat}` · *{scope_lbl}* ({f.stat().st_size:,} bytes)  \n{desc}")
            with col_b:
                st.download_button(
                    label="Download CSV",
                    data=f.read_bytes(),
                    file_name=f.name,
                    mime="text/csv",
                    key=f"exp_{f.parent.name}_{f.name}",
                )
