"""Reusable Plotly visualizations for GSR Intelligence (data-driven only)."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from dashboard.theme import MODEL_COLORS, PALETTE, style_plotly
from src.config import MARKET_LABELS


def plot_gsr_timeseries(shock_flags: pd.DataFrame) -> go.Figure:
    """Plot Six-Market vs Four-Bucket Family-Balanced monthly GSR scores."""
    df = shock_flags.reset_index()
    split_date = df.loc[df["Sample_Split"] == "Test", "Date"].min()

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Six_Market_GSR"],
            name="Six-Market Monthly GSR (%)",
            mode="lines",
            line=dict(color=PALETTE["navy"], width=1.6),
            opacity=0.88,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Family_Balanced_GSR_4Bucket"],
            name="Four-Bucket Family-Balanced GSR (%)",
            mode="lines",
            line=dict(color=PALETTE["accent"], width=1.4, dash="dot"),
            opacity=0.85,
        )
    )
    if pd.notna(split_date):
        fig.add_vline(
            x=split_date,
            line_dash="dash",
            line_color=PALETTE["amber"],
            line_width=1.4,
        )
        fig.add_annotation(
            x=split_date,
            y=102,
            text="Held-out test split →",
            showarrow=False,
            xanchor="left",
            font=dict(size=10, color=PALETTE["amber"]),
        )
    fig.update_yaxes(title_text="GSR Score (0–100)", range=[0, 108])
    return style_plotly(
        fig,
        height=390,
        title="Monthly Global Synchronisation Risk — Two Distinct Definitions",
    )


def plot_market_prices_indexed(prices_common: pd.DataFrame, selected_cols: list[str]) -> go.Figure:
    """Plot selected benchmark prices indexed to 100 at their start date."""
    fig = go.Figure()
    for i, col in enumerate(selected_cols):
        series = prices_common[col].dropna()
        if series.empty:
            continue
        indexed = (series / series.iloc[0]) * 100.0
        fig.add_trace(
            go.Scatter(
                x=indexed.index,
                y=indexed,
                name=MARKET_LABELS.get(col, col),
                mode="lines",
                line=dict(color=PALETTE["series"][i % len(PALETTE["series"])], width=1.6),
            )
        )
    fig.update_yaxes(title_text="Price Index (Start = 100)")
    return style_plotly(fig, height=370, title="Indexed Monthly Energy Benchmark Prices")


def plot_market_volatility(volatility_common: pd.DataFrame, selected_cols: list[str]) -> go.Figure:
    """Plot backward-looking 12-month rolling volatility of monthly % returns."""
    fig = go.Figure()
    for i, col in enumerate(selected_cols):
        if col not in volatility_common.columns:
            continue
        fig.add_trace(
            go.Scatter(
                x=volatility_common.index,
                y=volatility_common[col],
                name=MARKET_LABELS.get(col, col),
                mode="lines",
                line=dict(color=PALETTE["series"][i % len(PALETTE["series"])], width=1.4),
            )
        )
    fig.update_yaxes(title_text="Rolling Std Dev (% Monthly Return)")
    return style_plotly(fig, height=350, title="12-Month Rolling Energy Price Volatility (Backward-Looking)")


def plot_shock_distribution(shock_dist: pd.DataFrame) -> go.Figure:
    """Bar chart of simultaneous market shock counts."""
    fig = px.bar(
        shock_dist,
        x="Number_of_Markets_in_Disruption",
        y="Months",
        text="Months",
        color_discrete_sequence=[PALETTE["accent"]],
    )
    fig.update_traces(textposition="outside")
    fig.update_xaxes(title_text="Simultaneous Markets in Disruption", dtick=1)
    fig.update_yaxes(title_text="Number of Months")
    return style_plotly(fig, height=330, title="Monthly Simultaneous Shock-Count Distribution")


def plot_jaccard_heatmap(jaccard_matrix: pd.DataFrame) -> go.Figure:
    """Heatmap of pairwise Jaccard shock similarity across the 6 benchmarks."""
    labels = [MARKET_LABELS.get(c, c) for c in jaccard_matrix.columns]
    fig = go.Figure(
        data=go.Heatmap(
            z=jaccard_matrix.values,
            x=labels,
            y=labels,
            colorscale="YlOrRd",
            zmin=0,
            zmax=1,
            text=jaccard_matrix.round(3).values,
            texttemplate="%{text}",
            colorbar=dict(title="Jaccard"),
        )
    )
    return style_plotly(fig, height=410, title="Pairwise Energy-Market Shock Similarity (Jaccard Index)")


def plot_lead_lag_bar(lead_lag_df: pd.DataFrame, lag: int, metric: str = "Pearson_r") -> go.Figure:
    """Top cross-market lagged correlation pairs (association only, not causation)."""
    sub = lead_lag_df[lead_lag_df["Lag_Months"] == lag].copy()
    sub["Pair"] = sub["Source_Market"] + " → " + sub["Target_Market"]
    sub = sub.reindex(sub[metric].abs().sort_values(ascending=True).index).tail(12)

    colors = [PALETTE["accent"] if v >= 0 else PALETTE["coral"] for v in sub[metric]]
    fig = go.Figure(
        go.Bar(
            x=sub[metric],
            y=sub["Pair"],
            orientation="h",
            marker_color=colors,
            text=sub[metric].round(3),
            textposition="outside",
        )
    )
    fig.update_xaxes(title_text=f"{metric.replace('_', ' ')} (Lag = {lag} months)", range=[-0.6, 0.7])
    fig.update_yaxes(title_text="")
    return style_plotly(
        fig,
        height=390,
        title=f"Strongest Cross-Market Associations at Lag {lag} Month(s) (Non-Causal)",
    )


def plot_country_exposure(model_panel: pd.DataFrame) -> go.Figure:
    """Time series of net energy imports (% of energy use) for IND, JPN, ZAF."""
    fig = go.Figure()
    for i, (code, grp) in enumerate(model_panel.groupby("Country")):
        name = grp["Country_Name"].iloc[0]
        fig.add_trace(
            go.Scatter(
                x=grp["Year"],
                y=grp["Energy_Dependency"],
                name=f"{name} ({code})",
                mode="lines+markers",
                line=dict(color=PALETTE["series"][i], width=2),
                marker=dict(size=5),
            )
        )
    fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["muted"], line_width=1.2)
    fig.update_yaxes(title_text="Net Energy Imports (% of Energy Use)")
    fig.update_xaxes(title_text="Year")
    return style_plotly(
        fig,
        height=350,
        title="Net Energy Import Dependency (Positive = Importer, Negative = Exporter)",
    )


def plot_sector_growth_panel(model_panel: pd.DataFrame, sector: str) -> go.Figure:
    """Annual real value-added growth (%) for the selected evaluated sector."""
    col = f"{sector}_Growth"
    fig = go.Figure()
    for i, (code, grp) in enumerate(model_panel.groupby("Country")):
        name = grp["Country_Name"].iloc[0]
        fig.add_trace(
            go.Scatter(
                x=grp["Year"],
                y=grp[col],
                name=f"{name} ({code})",
                mode="lines+markers",
                line=dict(color=PALETTE["series"][i], width=1.9),
                marker=dict(size=5),
            )
        )
    fig.add_hline(y=0, line_dash="dot", line_color=PALETTE["muted"])
    fig.add_vline(x=2017.5, line_dash="dash", line_color=PALETTE["amber"])
    fig.update_yaxes(title_text=f"{sector} Growth (% YoY)")
    fig.update_xaxes(title_text="Year")
    return style_plotly(
        fig,
        height=340,
        title=f"Annual {sector} Real Value-Added Growth (Train ≤ 2017 | Test ≥ 2018)",
    )


def plot_model_metric_comparison(overall_df: pd.DataFrame, metric: str = "MAE", title: str = "") -> go.Figure:
    """Compare models side by side on MAE or RMSE."""
    df = overall_df.copy()
    colors = [MODEL_COLORS.get(m, PALETTE["slate"]) for m in df["Model"]]
    fig = go.Figure(
        go.Bar(
            x=df["Model"],
            y=df[metric],
            marker_color=colors,
            text=df[metric].round(3),
            textposition="outside",
            cliponaxis=False,
        )
    )
    max_val = float(df[metric].max()) if not df.empty else 1.0
    fig.update_yaxes(
        title_text=f"{metric} (percentage points)",
        range=[0, max_val * 1.22],
    )
    fig.update_xaxes(title_text="")
    return style_plotly(
        fig,
        height=360,
        title=title or f"Overall Test-Period {metric} Comparison (n = 42 records)",
    )


def plot_sector_model_comparison(sector_df: pd.DataFrame, metric: str = "MAE") -> go.Figure:
    """Grouped bar chart of sector-level MAE/RMSE across models."""
    fig = px.bar(
        sector_df,
        x="Model",
        y=metric,
        color="Sector",
        barmode="group",
        text=sector_df[metric].round(3),
        color_discrete_map={
            "Agriculture": PALETTE["emerald"],
            "Manufacturing": PALETTE["navy"],
        },
    )
    fig.update_traces(textposition="outside")
    fig.update_yaxes(title_text=f"{metric} (percentage points)")
    fig.update_xaxes(title_text="")
    return style_plotly(fig, height=370, title=f"Sector-Level Test-Period {metric} (n = 21 per sector)")


def plot_actual_vs_predicted(preds_df: pd.DataFrame, model_name: str, sector: str) -> go.Figure:
    """Plot actual vs predicted growth with uncalibrated empirical residual bands."""
    sub = preds_df[(preds_df["Model"] == model_name) & (preds_df["Sector"] == sector)].copy()
    sub = sub.sort_values(["Country", "Year"])
    sub["Label"] = sub["Country"] + " " + sub["Year"].astype(str)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=sub["Label"],
            y=sub["Uncalibrated_P90_Bound"],
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sub["Label"],
            y=sub["Uncalibrated_P10_Bound"],
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor="rgba(14, 116, 144, 0.14)",
            name="Uncalibrated Empirical Residual Band (Train P10–P90)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sub["Label"],
            y=sub["Actual_Growth"],
            mode="markers+lines",
            name="Actual Growth (%)",
            line=dict(color=PALETTE["navy"], width=1.8),
            marker=dict(size=7),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=sub["Label"],
            y=sub["Predicted_Growth"],
            mode="markers+lines",
            name="Predicted Growth (%)",
            line=dict(color=PALETTE["accent"], width=1.8, dash="dash"),
            marker=dict(size=6, symbol="diamond"),
        )
    )
    fig.update_xaxes(tickangle=-45, title_text="")
    fig.update_yaxes(title_text=f"{sector} Growth (% YoY)")
    return style_plotly(
        fig,
        height=390,
        title=f"{model_name} — {sector}: Actual vs Predicted (2018–2024 Holdout)",
    )


def plot_backtest_trajectory(bt_folds: pd.DataFrame, models: list[str]) -> go.Figure:
    """Yearly expanding-window backtest MAE across chronological test years."""
    sub = bt_folds[bt_folds["Model"].isin(models)]
    yearly = sub.groupby(["Test_Year", "Model"])["Absolute_Error"].mean().reset_index()

    fig = go.Figure()
    for m in models:
        mdf = yearly[yearly["Model"] == m].sort_values("Test_Year")
        fig.add_trace(
            go.Scatter(
                x=mdf["Test_Year"],
                y=mdf["Absolute_Error"],
                name=m,
                mode="lines+markers",
                line=dict(color=MODEL_COLORS.get(m, PALETTE["slate"]), width=1.9),
                marker=dict(size=6),
            )
        )
    fig.update_xaxes(title_text="Out-of-Sample Test Year", dtick=1)
    fig.update_yaxes(title_text="Mean Absolute Error (pp)")
    return style_plotly(
        fig,
        height=370,
        title="Expanding-Window 1-Year-Ahead Backtest MAE by Year (2013–2024)",
    )


def plot_five_country_series(
    wide_df: pd.DataFrame,
    column: str,
    title: str,
    y_label: str,
    highlight_country: str | None = None,
) -> go.Figure:
    """Plot an authentic World Bank indicator across the 5 countries (IND, JPN, ZAF, USA, CHN)."""
    fig = go.Figure()
    if column not in wide_df.columns:
        return style_plotly(fig, height=370, title=f"{title} (Unavailable)")
    countries = sorted(wide_df["Country"].unique().tolist())
    for i, code in enumerate(countries):
        grp = wide_df[wide_df["Country"] == code].sort_values("Year")
        valid = grp[grp[column].notna()]
        if valid.empty:
            continue
        name = f"{valid['Country_Name'].iloc[0]} ({code})"
        is_hi = highlight_country == code
        fig.add_trace(
            go.Scatter(
                x=valid["Year"],
                y=valid[column],
                name=name,
                mode="lines+markers",
                line=dict(
                    color=PALETTE["series"][i % len(PALETTE["series"])],
                    width=3.0 if is_hi else 1.7,
                ),
                marker=dict(size=6 if is_hi else 4),
                opacity=1.0 if (not highlight_country or is_hi) else 0.45,
            )
        )
    if column in ("Energy_Dependency", "Agriculture_Growth", "Manufacturing_Growth", "GDP_Growth"):
        fig.add_hline(y=0, line_dash="dash", line_color=PALETTE["muted"], line_width=1.1)
    fig.update_xaxes(title_text="Year")
    fig.update_yaxes(title_text=y_label)
    return style_plotly(fig, height=370, title=title)


def plot_actual_vs_predicted_simple(df: pd.DataFrame, title: str, y_label: str) -> go.Figure:
    """Plot actual vs predicted YoY growth for any holdout or backtest slice."""
    ordered = df.sort_values(["Country", "Year"]).copy()
    ordered["Label"] = ordered["Country"] + " " + ordered["Year"].astype(str)
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=ordered["Label"],
            y=ordered["Actual_Growth"],
            mode="markers+lines",
            name="Actual Growth (%)",
            line=dict(color=PALETTE["navy"], width=2.0),
            marker=dict(size=6),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=ordered["Label"],
            y=ordered["Predicted_Growth"],
            mode="markers+lines",
            name="Predicted Growth (%)",
            line=dict(color=PALETTE["accent"], width=2.0, dash="dash"),
            marker=dict(size=6, symbol="diamond"),
        )
    )
    fig.update_xaxes(tickangle=-45, title_text="")
    fig.update_yaxes(title_text=y_label)
    return style_plotly(fig, height=380, title=title)


def plot_monthly_gsr_timeline(shock_flags: pd.DataFrame) -> go.Figure:
    """Monthly GSR = (Markets_In_Disruption / 6) * 100 across the selected window."""
    df = shock_flags.reset_index()
    split_date = df.loc[df["Sample_Split"] == "Test", "Date"].min()

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Six_Market_GSR"],
            name="Monthly GSR = (Shocked Markets / 6) × 100",
            mode="lines",
            fill="tozeroy",
            fillcolor="rgba(14, 116, 144, 0.14)",
            line=dict(color=PALETTE["navy"], width=1.6),
        )
    )
    if pd.notna(split_date):
        fig.add_vline(
            x=split_date,
            line_dash="dash",
            line_color=PALETTE["amber"],
            line_width=1.3,
        )
        fig.add_annotation(
            x=split_date,
            y=102,
            text="Held-out test split →",
            showarrow=False,
            xanchor="left",
            font=dict(size=10, color=PALETTE["amber"]),
        )
    fig.update_yaxes(title_text="Monthly GSR (%)", range=[0, 108])
    return style_plotly(
        fig,
        height=350,
        title="Monthly Global Synchronisation Risk (GSR) Timeline",
    )


def plot_monthly_family_gsr(shock_flags: pd.DataFrame) -> go.Figure:
    """Plot monthly intra-family synchronisation scores for Oil, Natural Gas, and Coal."""
    df = shock_flags.reset_index()
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Oil_Family_GSR"],
            name="Oil (1 market: Brent)",
            mode="lines",
            line=dict(color=PALETTE["navy"], width=1.4),
            opacity=0.85,
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Natural_Gas_Family_GSR"],
            name="Natural Gas (3 markets: US, EU, Japan LNG)",
            mode="lines",
            line=dict(color=PALETTE["accent"], width=1.7),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=df["Date"],
            y=df["Coal_Family_GSR"],
            name="Coal (2 markets: AU, ZA)",
            mode="lines",
            line=dict(color=PALETTE["amber"], width=1.6),
        )
    )
    fig.update_yaxes(title_text="Family Shock Score (%)", range=[0, 108])
    return style_plotly(
        fig,
        height=360,
        title="Monthly Energy-Family Synchronisation Scores (Oil, Natural Gas, Coal)",
    )


def plot_monthly_gsr_heatmap(heatmap_df: pd.DataFrame) -> go.Figure:
    """Year-vs-Month heatmap of Monthly Six-Market GSR percentages."""
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    cols = [m for m in range(1, 13) if m in heatmap_df.columns]
    x_labels = [month_names[m - 1] for m in cols]
    z_vals = heatmap_df[cols].values
    fig = go.Figure(
        data=go.Heatmap(
            z=z_vals,
            x=x_labels,
            y=heatmap_df.index.astype(str).tolist(),
            colorscale=[[0.0, "#F7F7F8"], [0.25, "#F5E8E9"], [0.55, "#C7474F"], [1.0, "#6D1725"]],
            zmin=0,
            zmax=100,
            colorbar=dict(title="GSR %"),
            hovertemplate="Year %{y} · %{x}<br>Monthly GSR: %{z:.1f}%<extra></extra>",
        )
    )
    fig.update_xaxes(title_text="Month")
    fig.update_yaxes(title_text="Year", autorange="reversed")
    return style_plotly(
        fig,
        height=540,
        title="Monthly Global Synchronisation Risk (%) — Year vs Month Heatmap",
    )


def plot_monthly_gsr_outlook(outlook_df: pd.DataFrame) -> go.Figure:
    """Chronological 1-month-ahead Ridge AR(3)+Volatility Monthly GSR vs Actual."""
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=outlook_df["Date"],
            y=outlook_df["Uncalibrated_P90_Bound"],
            mode="lines",
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=outlook_df["Date"],
            y=outlook_df["Uncalibrated_P10_Bound"],
            mode="lines",
            line=dict(width=0),
            fill="tonexty",
            fillcolor="rgba(165, 40, 53, 0.12)",
            name="Uncalibrated Train P10–P90 Residual Band",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=outlook_df["Date"],
            y=outlook_df["Actual_Monthly_GSR"],
            mode="lines",
            name="Actual Monthly GSR (%)",
            line=dict(color=PALETTE["burgundy"], width=1.8),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=outlook_df["Date"],
            y=outlook_df["Predicted_Monthly_GSR"],
            mode="lines",
            name="1-Month-Ahead Ridge AR(3)+Vol Estimate (%)",
            line=dict(color=PALETTE["accent"], width=1.8, dash="dash"),
        )
    )
    fig.update_yaxes(title_text="Monthly GSR (%)", range=[0, 108])
    return style_plotly(
        fig,
        height=360,
        title="Out-of-Sample 1-Month-Ahead Monthly GSR Estimate vs Actual (Test Split)",
    )


def plot_multisector_associations(assoc_df: pd.DataFrame, sector: str) -> go.Figure:
    """Bar chart of lagged energy-shock correlation across the 5 countries for a sector."""
    sub = assoc_df[assoc_df["Sector"] == sector].dropna(subset=["Pearson_r_Lag1_Shocks"]).copy()
    sub["Label"] = sub["Country"] + " (" + sub["Indicator"].str.replace("_", " ").str.slice(0, 22) + ")"
    colors = [PALETTE["burgundy"] if v < 0 else PALETTE["accent"] for v in sub["Pearson_r_Lag1_Shocks"]]
    fig = go.Figure(
        go.Bar(
            x=sub["Label"],
            y=sub["Pearson_r_Lag1_Shocks"],
            marker_color=colors,
            text=sub["Pearson_r_Lag1_Shocks"].round(3),
            textposition="outside",
            cliponaxis=False,
        )
    )
    fig.update_yaxes(title_text="Pearson r (Lag-1 Energy Shocks)", range=[-0.85, 0.85])
    fig.update_xaxes(tickangle=-20)
    return style_plotly(
        fig,
        height=360,
        title=f"{sector} — Descriptive Lag-1 Shock Association Across Countries (Non-Causal)",
    )
