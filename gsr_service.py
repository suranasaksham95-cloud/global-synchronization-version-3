"""Read-only ML integration and data service for the GSR FastAPI backend.

Loads persisted, versioned Ridge pipelines (.joblib) and verified datasets/outputs
once at startup — never silently retrains on visitor page loads and never exposes
local filesystem paths or fabricates missing observations.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

# Allow importing the preserved core GSR Python engine from workspace root
WORKSPACE_ROOT = Path(os.getenv("GSR_DATA_ROOT", str(Path(__file__).resolve().parents[2]))).resolve()
if str(WORKSPACE_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKSPACE_ROOT))

from src.config import (  # noqa: E402
    COUNTRIES as ORIG_COUNTRIES,
    ENERGY_MARKETS,
    EVIDENCE_EXPORTS_DIR,
    MARKET_LABELS,
    OUTPUTS_DIR,
    PROCESSED_DATA_DIR,
)
from src.energy_analytics import run_energy_analytics  # noqa: E402
from src.five_country_pipeline import (  # noqa: E402
    FIVE_COUNTRIES,
    FIVE_COUNTRY_OUT_DIR,
    FIVE_COUNTRY_PROCESSED_DIR,
)
from src.modelling import EXTENSION_MODEL_SPECS, ORIGINAL_MODEL_SPECS  # noqa: E402
from src.prediction_engine import (  # noqa: E402
    MODELS_DIR,
    build_2025_observed_input_rows,
    compute_subset_metrics,
    get_model_coefficients,
    load_saved_pipeline,
    predict_custom_scenario,
)


def _clean_json(val: Any) -> Any:
    """Recursively convert NaN/Inf/numpy scalars to JSON-safe Python values."""
    if isinstance(val, dict):
        return {str(k): _clean_json(v) for k, v in val.items()}
    if isinstance(val, list):
        return [_clean_json(v) for v in val]
    if isinstance(val, (np.integer,)):
        return int(val)
    if isinstance(val, (np.floating, float)):
        return None if (np.isnan(val) or np.isinf(val)) else round(float(val), 6)
    if isinstance(val, (np.bool_, bool)):
        return bool(val)
    if pd.isna(val):
        return None
    return val


def _df_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    return [_clean_json(r) for r in df.to_dict(orient="records")]


class GSRService:
    """Singleton read-only service holding loaded models and verified tables."""

    def __init__(self) -> None:
        self.loaded = False
        self._load_all()

    def _load_all(self) -> None:
        # Energy analytics (deterministic calculations from cleaned World Bank CMO CSV)
        self.energy = run_energy_analytics()

        # V1 original 3-country datasets & evidence exports
        self.v1_panel = pd.read_csv(PROCESSED_DATA_DIR / "gsr_integrated_panel_reconstructed.csv")
        self.v1_exposure = pd.read_csv(EVIDENCE_EXPORTS_DIR / "country_exposure_summary.csv")
        self.v1_ev_overall = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "original_models_overall_vs_saved_evidence.csv"
        )
        self.v1_ev_sector = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "original_models_sector_vs_saved_evidence.csv"
        )
        self.v1_paired = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "original_models_paired_comparisons.csv"
        )
        self.all_models_overall = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "model_comparison_all_models.csv"
        )
        self.ext_sector = pd.read_csv(EVIDENCE_EXPORTS_DIR / "extension_models_sector.csv")
        self.ext_paired = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "extension_models_paired_comparisons.csv"
        )
        self.actual_vs_pred = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "actual_vs_predicted_all_models.csv"
        )
        self.bt_expanding_sum = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "expanding_window_backtest_summary.csv"
        )
        self.bt_expanding_preds = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "expanding_window_backtest_predictions.csv"
        )
        self.bt_rolling_sum = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "rolling_window_backtest_summary.csv"
        )
        self.bt_rolling_preds = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "rolling_window_backtest_predictions.csv"
        )
        self.estimates_2025 = pd.read_csv(
            EVIDENCE_EXPORTS_DIR / "observed_2024_to_2025_estimates.csv"
        )
        self.inputs_2025 = build_2025_observed_input_rows(
            self.v1_panel,
            self.energy["annual_6_market"],
            self.energy["annual_3_family"],
        )

        # V2 five-country expansion data (separate version — never overwrites v1!)
        self.v2_wide = pd.read_csv(FIVE_COUNTRY_PROCESSED_DIR / "five_country_indicators_wide.csv")
        self.v2_meta = pd.read_csv(FIVE_COUNTRY_PROCESSED_DIR / "five_country_indicator_metadata.csv")
        self.v2_panel = pd.read_csv(FIVE_COUNTRY_PROCESSED_DIR / "five_country_model_panel.csv")
        self.v2_overall = pd.read_csv(FIVE_COUNTRY_OUT_DIR / "five_country_overall_performance.csv")
        self.v2_sector = pd.read_csv(FIVE_COUNTRY_OUT_DIR / "five_country_sector_performance.csv")
        self.v2_preds = pd.read_csv(FIVE_COUNTRY_OUT_DIR / "five_country_predictions.csv")
        self.v2_ag_all5_perf = pd.read_csv(
            FIVE_COUNTRY_OUT_DIR / "five_country_agriculture_all5_performance.csv"
        )
        self.v2_ag_all5_preds = pd.read_csv(
            FIVE_COUNTRY_OUT_DIR / "five_country_agriculture_all5_predictions.csv"
        )
        self.v2_summary_meta = json.loads(
            (FIVE_COUNTRY_OUT_DIR / "five_country_summary_metadata.json").read_text(encoding="utf-8")
        )

        # Validation metadata
        self.validation_summary = json.loads(
            (OUTPUTS_DIR / "data_validation_summary.json").read_text(encoding="utf-8")
        )

        # Load persisted trained model registries & sklearn Pipelines (.joblib)
        self.holdout_registry = json.loads(
            (MODELS_DIR / "holdout_2002_2017" / "model_registry.json").read_text(encoding="utf-8")
        )
        self.full_registry = json.loads(
            (MODELS_DIR / "full_2002_2024" / "model_registry.json").read_text(encoding="utf-8")
        )
        self.holdout_bundle: dict[tuple[str, str], dict[str, Any]] = {}
        self.full_bundle: dict[tuple[str, str], dict[str, Any]] = {}

        for reg, subdir, target_bundle in (
            (self.holdout_registry, "holdout_2002_2017", self.holdout_bundle),
            (self.full_registry, "full_2002_2024", self.full_bundle),
        ):
            for entry in reg["models"]:
                pipe = load_saved_pipeline(entry["sector"], entry["model_name"], subdir=subdir)
                target_bundle[(entry["sector"], entry["model_name"])] = {
                    **entry,
                    "pipeline": pipe,
                    "resid_p10": entry["uncalibrated_resid_p10"],
                    "resid_p90": entry["uncalibrated_resid_p90"],
                }

        # Strict allowlist of public downloadable evidence files
        self.evidence_catalog = self._build_evidence_catalog()
        self.loaded = True

    def _build_evidence_catalog(self) -> list[dict[str, Any]]:
        entries: list[tuple[str, str, str, str, Path]] = [
            ("v1_overall_vs_saved", "Original 4 Models vs Saved Evidence (CSV)", "Model Evaluation", "text/csv", EVIDENCE_EXPORTS_DIR / "original_models_overall_vs_saved_evidence.csv"),
            ("v1_sector_vs_saved", "Sector-Level Holdout vs Saved Evidence (CSV)", "Model Evaluation", "text/csv", EVIDENCE_EXPORTS_DIR / "original_models_sector_vs_saved_evidence.csv"),
            ("v1_paired", "Original Paired Model Comparisons (CSV)", "Model Evaluation", "text/csv", EVIDENCE_EXPORTS_DIR / "original_models_paired_comparisons.csv"),
            ("all_models_cmp", "All Models Comparison — Holdout (CSV)", "Model Evaluation", "text/csv", EVIDENCE_EXPORTS_DIR / "model_comparison_all_models.csv"),
            ("actual_vs_pred", "Actual vs Predicted — All Models (CSV)", "Predictions", "text/csv", EVIDENCE_EXPORTS_DIR / "actual_vs_predicted_all_models.csv"),
            ("bt_expanding_sum", "Expanding-Window Backtest Summary (CSV)", "Backtesting", "text/csv", EVIDENCE_EXPORTS_DIR / "expanding_window_backtest_summary.csv"),
            ("bt_expanding_preds", "Expanding-Window Backtest Predictions (CSV)", "Backtesting", "text/csv", EVIDENCE_EXPORTS_DIR / "expanding_window_backtest_predictions.csv"),
            ("bt_rolling_sum", "Rolling 10-Yr Backtest Summary (CSV)", "Backtesting", "text/csv", EVIDENCE_EXPORTS_DIR / "rolling_window_backtest_summary.csv"),
            ("bt_rolling_preds", "Rolling 10-Yr Backtest Predictions (CSV)", "Backtesting", "text/csv", EVIDENCE_EXPORTS_DIR / "rolling_window_backtest_predictions.csv"),
            ("thresholds", "Training-Only 95th-Pct Shock Thresholds (CSV)", "Energy & GSR", "text/csv", EVIDENCE_EXPORTS_DIR / "training_only_thresholds.csv"),
            ("shock_dist", "Six-Market Shock Count Distribution (CSV)", "Energy & GSR", "text/csv", EVIDENCE_EXPORTS_DIR / "six_market_shock_distribution.csv"),
            ("jaccard", "Shock Jaccard Similarity Matrix (CSV)", "Synchronisation", "text/csv", EVIDENCE_EXPORTS_DIR / "shock_jaccard_similarity_matrix.csv"),
            ("lead_lag_train", "Cross-Market Lead-Lag (Train Split, CSV)", "Synchronisation", "text/csv", EVIDENCE_EXPORTS_DIR / "cross_market_lead_lag_train.csv"),
            ("country_exposure", "Country Energy Exposure Summary (CSV)", "Countries", "text/csv", EVIDENCE_EXPORTS_DIR / "country_exposure_summary.csv"),
            ("est_2025", "Observed-2024 → 2025 Estimates (CSV)", "Predictions", "text/csv", EVIDENCE_EXPORTS_DIR / "observed_2024_to_2025_estimates.csv"),
            ("v2_overall", "v2 Four-Validated-Country Evaluation (CSV)", "v2 Five-Country", "text/csv", FIVE_COUNTRY_OUT_DIR / "five_country_overall_performance.csv"),
            ("v2_sector", "v2 Sector Performance (CSV)", "v2 Five-Country", "text/csv", FIVE_COUNTRY_OUT_DIR / "five_country_sector_performance.csv"),
            ("v2_ag_all5", "v2 All-5-Country Agriculture Evaluation (CSV)", "v2 Five-Country", "text/csv", FIVE_COUNTRY_OUT_DIR / "five_country_agriculture_all5_performance.csv"),
            ("v2_meta", "v2 Five-Country Indicator Metadata (CSV)", "v2 Five-Country", "text/csv", FIVE_COUNTRY_PROCESSED_DIR / "five_country_indicator_metadata.csv"),
            ("v2_panel", "v2 Comparable Model Panel (IND/JPN/USA/ZAF, CSV)", "Datasets", "text/csv", FIVE_COUNTRY_PROCESSED_DIR / "five_country_model_panel.csv"),
            ("energy_clean", "Cleaned World Bank Monthly Energy Prices (CSV)", "Datasets", "text/csv", PROCESSED_DATA_DIR / "energy_prices_clean.csv"),
            ("report_data_prep", "Data Preparation & Validation Report (MD)", "Documentation", "text/markdown", OUTPUTS_DIR / "data_preparation_report.md"),
            ("report_features", "Feature Documentation (MD)", "Documentation", "text/markdown", OUTPUTS_DIR / "feature_documentation.md"),
            ("report_eval", "Model Evaluation Report (MD)", "Documentation", "text/markdown", OUTPUTS_DIR / "model_evaluation_report.md"),
            ("report_v2", "Five-Country Data Quality Report (MD)", "Documentation", "text/markdown", FIVE_COUNTRY_OUT_DIR / "five_country_data_quality_report.md"),
            ("chart_mae", "Chart: Original Models Overall MAE/RMSE (PNG)", "Charts", "image/png", OUTPUTS_DIR / "charts" / "original_models_overall_mae_rmse.png"),
            ("chart_sector", "Chart: Original Models Sector MAE (PNG)", "Charts", "image/png", OUTPUTS_DIR / "charts" / "original_models_sector_mae.png"),
            ("chart_holdout", "Chart: Baseline Actual vs Predicted (PNG)", "Charts", "image/png", OUTPUTS_DIR / "charts" / "baseline_actual_vs_predicted_holdout.png"),
            ("chart_bt_cmp", "Chart: Expanding vs Rolling Backtest (PNG)", "Charts", "image/png", OUTPUTS_DIR / "charts" / "backtest_expanding_vs_rolling_mae.png"),
            ("chart_bt_yr", "Chart: Yearly Expanding Backtest MAE (PNG)", "Charts", "image/png", OUTPUTS_DIR / "charts" / "expanding_backtest_yearly_mae.png"),
            ("bundle_zip", "GSR Intelligence Evidence Bundle (ZIP)", "Bundles", "application/zip", WORKSPACE_ROOT / "GSR_Intelligence_Evidence_Bundle.zip"),
        ]
        catalog = []
        for fid, title, category, media_type, path in entries:
            if path.exists():
                catalog.append(
                    {
                        "id": fid,
                        "title": title,
                        "category": category,
                        "filename": path.name,
                        "media_type": media_type,
                        "size_bytes": path.stat().st_size,
                        "_path": path,
                    }
                )
        return catalog

    def get_public_evidence_list(self) -> list[dict[str, Any]]:
        return [
            {k: v for k, v in item.items() if k != "_path"}
            for item in self.evidence_catalog
        ]

    def resolve_evidence_file(self, file_id: str) -> dict[str, Any] | None:
        for item in self.evidence_catalog:
            if item["id"] == file_id:
                return item
        return None

    # ── Endpoint Payload Builders ────────────────────────────────────────────

    def health(self) -> dict[str, Any]:
        return {
            "status": "ok",
            "models_loaded_holdout": len(self.holdout_bundle),
            "models_loaded_full": len(self.full_bundle),
            "energy_rows": int(self.validation_summary["energy_validation"]["rows"]),
            "common_energy_months": int(len(self.energy["returns_common"])),
            "v1_panel_rows": int(len(self.v1_panel)),
            "v2_panel_rows": int(len(self.v2_panel)),
            "v2_panel_countries": sorted(self.v2_panel["Country"].unique().tolist()),
        }

    def overview(self) -> dict[str, Any]:
        ev_rows = _df_records(self.v1_ev_overall)
        base_row = next(r for r in ev_rows if r["Model"] == "Baseline")
        max_diff = max(abs(r["MAE_Diff_Recomputed_Minus_Saved"]) for r in ev_rows)
        return {
            "name": "Global Synchronisation Risk (GSR)",
            "tagline": "Understanding Global Energy Disruptions and Economic Vulnerability.",
            "kpis": {
                "energy_benchmarks": len(ENERGY_MARKETS),
                "common_energy_months": len(self.energy["returns_common"]),
                "energy_date_start": str(self.energy["returns_common"].index.min().date()),
                "energy_date_end": str(self.energy["returns_common"].index.max().date()),
                "v1_panel_rows": len(self.v1_panel),
                "v1_countries": list(ORIG_COUNTRIES.keys()),
                "v2_requested_countries": list(FIVE_COUNTRIES.keys()),
                "v2_validated_comparable_countries": sorted(self.v2_panel["Country"].unique().tolist()),
                "best_v1_model": "Baseline",
                "best_v1_mae": base_row["MAE"],
                "max_evidence_mae_delta": round(max_diff, 6),
                "china_note": "CHN complete for Energy Dependency, Agriculture, GDP, CPI, Energy/Capita; missing NV.IND.MANF.KN (Manufacturing constant LCU).",
            },
            "gsr_definitions": [
                {
                    "id": "six_market",
                    "name": "Six-Market Monthly GSR Score",
                    "scale": "0–100%",
                    "description": "Fraction of the 6 benchmarks simultaneously exceeding their training-only 95th-percentile monthly return.",
                },
                {
                    "id": "four_bucket",
                    "name": "Four-Bucket Family-Balanced Monthly Score",
                    "scale": "0–100%",
                    "description": "Oil, Natural Gas (US/EU), Coal (AU/ZA), and LNG (Japan) weighted equally at 25% each.",
                },
                {
                    "id": "three_family",
                    "name": "Three-Family Annual Modelling Features",
                    "scale": "Annual shock-month counts (0–12)",
                    "description": "Groups Japan LNG into Natural Gas; produces lagged annual counts for Oil, Natural Gas, and Coal.",
                },
            ],
            "original_models_summary": ev_rows,
            "v2_models_summary": _df_records(self.v2_overall),
            "key_finding": (
                "Across both the original 3-country study (n=42) and the expanded 4-validated-country "
                "study (IND, JPN, USA, ZAF; n=56), simpler Baseline Ridge regression achieved lower "
                "overall MAE than Exposure-Aware, Synchronisation-Aware, and Family-Aware models."
            ),
        }

    def energy_markets(self) -> dict[str, Any]:
        prices = self.energy["prices_common"].copy()
        vol = self.energy["volatility_common"].copy()
        # Downsample quarterly? No — 514 months is small (<60 KB JSON) and gives authentic full resolution!
        price_records = []
        for dt, row in prices.iterrows():
            rec: dict[str, Any] = {"date": dt.strftime("%Y-%m")}
            for key, col in ENERGY_MARKETS.items():
                base_val = float(prices[col].iloc[0])
                rec[f"{key}_price"] = _clean_json(row[col])
                rec[f"{key}_index"] = _clean_json((row[col] / base_val) * 100.0)
                rec[f"{key}_vol"] = _clean_json(vol.loc[dt, col])
            price_records.append(rec)

        return {
            "benchmarks": [
                {"key": k, "column": c, "label": MARKET_LABELS[c]}
                for k, c in ENERGY_MARKETS.items()
            ],
            "train_period": f"{self.energy['train_returns'].index.min().strftime('%Y-%m')} to {self.energy['train_returns'].index.max().strftime('%Y-%m')}",
            "test_period": f"{self.energy['test_returns'].index.min().strftime('%Y-%m')} to {self.energy['test_returns'].index.max().strftime('%Y-%m')}",
            "thresholds": _df_records(self.energy["threshold_table"]),
            "timeseries": price_records,
            "annual_disruptions": _df_records(
                self.energy["annual_6_market"].query("Year >= 2000 and Year <= 2026")
            ),
        }

    def synchronisation(self, lag: int = 1, scope: str = "train") -> dict[str, Any]:
        flags = self.energy["shock_flags"].reset_index()
        gsr_series = [
            {
                "date": r.Date.strftime("%Y-%m"),
                "markets_disrupted": int(r.Markets_In_Disruption),
                "six_market_gsr": _clean_json(r.Six_Market_GSR),
                "four_bucket_gsr": _clean_json(r.Family_Balanced_GSR_4Bucket),
                "three_families": int(r.Three_Families_Shocked),
                "split": str(r.Sample_Split),
            }
            for r in flags.itertuples()
        ]
        ll_df = self.energy["lead_lag_train"] if scope == "train" else self.energy["lead_lag_full"]
        ll_filtered = ll_df[ll_df["Lag_Months"] == lag].copy()
        jac = self.energy["jaccard_matrix"].copy()
        labels = [MARKET_LABELS[c] for c in jac.columns]
        jac_rows = []
        for idx, col in enumerate(jac.index):
            row_dict: dict[str, Any] = {"market": MARKET_LABELS[col]}
            for jdx, c2 in enumerate(jac.columns):
                row_dict[labels[jdx]] = _clean_json(jac.iloc[idx, jdx])
            jac_rows.append(row_dict)

        return {
            "caution": "Statistical association only — cross-market correlation and lagged co-movement do NOT establish causation.",
            "gsr_series": gsr_series,
            "shock_distribution": _df_records(self.energy["shock_distribution"]),
            "jaccard_labels": labels,
            "jaccard_matrix": jac_rows,
            "lead_lag_lag": lag,
            "lead_lag_scope": scope,
            "lead_lag_pairs": _df_records(ll_filtered.head(15)),
            "annual_3_family": _df_records(
                self.energy["annual_3_family"].query("Year >= 2000 and Year <= 2026")
            ),
        }

    def countries_list(self) -> dict[str, Any]:
        cov_map = self.v2_summary_meta["coverage"]
        items = []
        for code, name in FIVE_COUNTRIES.items():
            sub = self.v2_wide[self.v2_wide["Country"] == code].sort_values("Year")
            in_v1 = code in ORIG_COUNTRIES
            in_v2_comparable = code in self.v2_panel["Country"].unique()
            avg_dep = float(sub["Energy_Dependency"].dropna().mean()) if sub["Energy_Dependency"].notna().any() else None
            avg_gdp = float(sub["GDP_Growth"].dropna().mean()) if "GDP_Growth" in sub and sub["GDP_Growth"].notna().any() else None
            avg_cpi = float(sub["CPI_Inflation"].dropna().mean()) if "CPI_Inflation" in sub and sub["CPI_Inflation"].notna().any() else None
            mfg_yrs = cov_map["Manufacturing"]["per_country"][code]["non_null_years"]
            agr_yrs = cov_map["Agriculture"]["per_country"][code]["non_null_years"]
            dep_yrs = cov_map["Energy_Dependency"]["per_country"][code]["non_null_years"]
            items.append(
                {
                    "code": code,
                    "name": name,
                    "in_v1_original_study": in_v1,
                    "in_v2_comparable_model_panel": in_v2_comparable,
                    "energy_trade_position": (
                        "Net Energy Importer" if (avg_dep is not None and avg_dep >= 0) else "Net Energy Exporter"
                    ),
                    "avg_energy_dependency_pct": _clean_json(avg_dep),
                    "avg_gdp_growth_pct": _clean_json(avg_gdp),
                    "avg_cpi_inflation_pct": _clean_json(avg_cpi),
                    "coverage_years": {
                        "Energy_Dependency": int(dep_yrs),
                        "Agriculture": int(agr_yrs),
                        "Manufacturing": int(mfg_yrs),
                        "Transportation": 0,
                    },
                    "data_note": (
                        "Complete for all core indicators (2000–2024)."
                        if in_v2_comparable
                        else "Complete for Energy Dependency, Agriculture, GDP, CPI, and Energy Use/Capita. Manufacturing (NV.IND.MANF.KN) has 0 observations in World Bank WDI — excluded from comparable Mfg modelling."
                    ),
                }
            )
        return {"countries": items, "metadata": _df_records(self.v2_meta)}

    def country_detail(self, code: str) -> dict[str, Any] | None:
        code_up = code.upper()
        if code_up not in FIVE_COUNTRIES:
            return None
        sub = self.v2_wide[self.v2_wide["Country"] == code_up].sort_values("Year").copy()
        sub["Agriculture_Growth"] = sub["Agriculture"].pct_change(fill_method=None) * 100.0
        sub["Manufacturing_Growth"] = sub["Manufacturing"].pct_change(fill_method=None) * 100.0
        summary = next(c for c in self.countries_list()["countries"] if c["code"] == code_up)
        return {
            "summary": summary,
            "timeseries": _df_records(sub),
        }

    def sectors(self) -> dict[str, Any]:
        return {
            "sectors": [
                {
                    "name": "Agriculture",
                    "indicator_code": "NV.AGR.TOTL.KN",
                    "validated_v1": True,
                    "v1_countries": ["IND", "JPN", "ZAF"],
                    "v2_countries_available": ["IND", "JPN", "ZAF", "CHN", "USA"],
                    "status": "Validated (v1: 3 countries, v2 comparable: 4 countries, v2 Agriculture-only: all 5 countries incl. CHN)",
                    "v1_metrics": _df_records(
                        self.v1_ev_sector[self.v1_ev_sector["Sector"] == "Agriculture"]
                    ),
                    "v2_metrics": _df_records(
                        self.v2_sector[self.v2_sector["Sector"] == "Agriculture"]
                    ),
                    "v2_all5_metrics": _df_records(self.v2_ag_all5_perf),
                },
                {
                    "name": "Manufacturing",
                    "indicator_code": "NV.IND.MANF.KN",
                    "validated_v1": True,
                    "v1_countries": ["IND", "JPN", "ZAF"],
                    "v2_countries_available": ["IND", "JPN", "ZAF", "USA"],
                    "status": "Validated (CHN unavailable in WDI NV.IND.MANF.KN — excluded honestly)",
                    "v1_metrics": _df_records(
                        self.v1_ev_sector[self.v1_ev_sector["Sector"] == "Manufacturing"]
                    ),
                    "v2_metrics": _df_records(
                        self.v2_sector[self.v2_sector["Sector"] == "Manufacturing"]
                    ),
                },
                {
                    "name": "Transportation",
                    "indicator_code": "NV.SRV.TRAN.KN",
                    "validated_v1": False,
                    "v1_countries": [],
                    "v2_countries_available": [],
                    "status": "UNAVAILABLE — 0/125 observations returned by World Bank WDI (not modelled or claimed validated)",
                    "v1_metrics": [],
                    "v2_metrics": [],
                },
            ]
        }

    def models_catalog(self) -> dict[str, Any]:
        models_out = []
        for (sector, name), entry in sorted(self.holdout_bundle.items()):
            coefs = get_model_coefficients(entry)
            models_out.append(
                {
                    "sector": sector,
                    "model_name": name,
                    "track": entry["track"],
                    "alpha": entry["alpha"],
                    "train_period": entry["train_period"],
                    "train_rows": entry["train_rows"],
                    "numeric_features": entry["numeric_features"],
                    "categorical_features": entry["categorical_features"],
                    "uncalibrated_resid_p10": _clean_json(entry["uncalibrated_resid_p10"]),
                    "uncalibrated_resid_p90": _clean_json(entry["uncalibrated_resid_p90"]),
                    "coefficients": _df_records(coefs),
                }
            )
        return {
            "original_models": list(ORIGINAL_MODEL_SPECS.keys()),
            "extension_models": list(EXTENSION_MODEL_SPECS.keys()),
            "models": models_out,
        }

    def evaluation(self) -> dict[str, Any]:
        return {
            "v1_overall_vs_saved": _df_records(self.v1_ev_overall),
            "v1_sector_vs_saved": _df_records(self.v1_ev_sector),
            "v1_paired_comparisons": _df_records(self.v1_paired),
            "all_models_holdout": _df_records(self.all_models_overall),
            "extension_sector": _df_records(self.ext_sector),
            "extension_paired": _df_records(self.ext_paired),
            "v2_overall": _df_records(self.v2_overall),
            "v2_sector": _df_records(self.v2_sector),
            "v2_meta": _clean_json(self.v2_summary_meta["experiment"]),
        }

    def historical_verification(
        self,
        mode: str = "holdout_2018_2024",
        country: str | None = None,
        sector: str | None = None,
        model: str | None = None,
    ) -> dict[str, Any]:
        if mode == "expanding_backtest_2013_2024":
            df = self.bt_expanding_preds.rename(columns={"Test_Year": "Year"}).copy()
            summary = self.bt_expanding_sum
        elif mode == "rolling_backtest_2012_2024":
            df = self.bt_rolling_preds.rename(columns={"Test_Year": "Year"}).copy()
            summary = self.bt_rolling_sum
        elif mode == "v2_holdout_2018_2024":
            df = self.v2_preds.copy()
            summary = self.v2_overall
        else:
            df = self.actual_vs_pred.rename(
                columns={"Prediction_Error_Actual_Minus_Predicted": "Error"}
            ).copy()
            summary = self.all_models_overall

        if country and country != "ALL":
            df = df[df["Country"] == country.upper()]
        if sector and sector != "ALL":
            df = df[df["Sector"] == sector]
        if model and model != "ALL":
            df = df[df["Model"] == model]

        return {
            "mode": mode,
            "summary": _df_records(summary),
            "metrics_filtered": _clean_json(compute_subset_metrics(df)),
            "records": _df_records(df.sort_values(["Model", "Sector", "Country", "Year"])),
        }

    def uncertainty(self) -> dict[str, Any]:
        return {
            "disclaimer": (
                "Shaded prediction bounds represent uncalibrated empirical P10–P90 residuals "
                "computed from training-period errors. They are NOT statistically calibrated "
                "80% confidence intervals and must not be interpreted as guaranteed probabilities."
            ),
            "holdout_hit_rates": _df_records(
                self.all_models_overall[
                    ["Model", "Track", "MAE", "RMSE", "Empirical_80pct_Band_Hit_Rate"]
                ]
            ),
            "expanding_vs_rolling": {
                "expanding": _df_records(self.bt_expanding_sum),
                "rolling": _df_records(self.bt_rolling_sum),
            },
            "limitations": [
                "Small annual sample size (v1: 69 country-year rows; v2 comparable: 92 rows).",
                "Baseline outperformed Exposure-Aware, Synchronisation-Aware, and Family-Aware overall in both v1 and v2.",
                "China Manufacturing (NV.IND.MANF.KN) and Transportation (NV.SRV.TRAN.KN) are unavailable in World Bank WDI.",
                "Cross-market lead-lag relationships reflect correlation, not proven causation.",
                "Linear Ridge regression cannot automatically capture structural regime breaks without explicit features.",
                "Observed-2024 → 2025 estimates lack realized 2025 World Bank targets; 2026+ scenarios rely on user assumptions.",
            ],
        }

    def run_prediction(
        self,
        country: str,
        sector: str,
        model: str,
        version: str,
        mode: str,
    ) -> dict[str, Any]:
        # Guard unsupported China Manufacturing request honestly
        if country == "CHN" and sector == "Manufacturing":
            raise ValueError(
                "Manufacturing data (NV.IND.MANF.KN) is unavailable for China (CHN) in World Bank WDI. "
                "Select Agriculture for CHN, or choose IND, JPN, ZAF, or USA for Manufacturing."
            )
        if version == "v1_original_3country" and country not in ORIG_COUNTRIES:
            raise ValueError(
                f"{country} is not in the preserved v1 original 3-country study (IND, JPN, ZAF). "
                "Switch version to 'v2_five_country' for USA (or CHN Agriculture)."
            )

        if mode == "estimate_2025_observed_2024":
            if country not in ORIG_COUNTRIES:
                raise ValueError(
                    "Observed-2024 → 2025 persisted bundle estimates are available for v1 countries (IND, JPN, ZAF) only."
                )
            sub = self.estimates_2025[
                (self.estimates_2025["Country"] == country)
                & (self.estimates_2025["Sector"] == sector)
                & (self.estimates_2025["Model"] == model)
            ]
            inp = self.inputs_2025[self.inputs_2025["Country"] == country]
            entry = self.full_bundle[(sector, model)]
            return {
                "mode": mode,
                "country": country,
                "sector": sector,
                "model": model,
                "estimate_label": "Observed-2024 → 2025 Out-of-Sample Estimate (No Actual 2025 Outcome Yet)",
                "records": _df_records(sub),
                "inputs_2024_used": _df_records(inp),
                "coefficients": _df_records(get_model_coefficients(entry)),
            }

        if version == "v2_five_country":
            if mode != "holdout_2018_2024":
                raise ValueError("v2 expansion currently supports 'holdout_2018_2024' evaluation.")
            if model not in ORIGINAL_MODEL_SPECS:
                raise ValueError(
                    "v2 five-country expansion evaluates the four original Ridge configurations only (Baseline, Exposure_Aware, Synchronisation_Aware, Family_Aware)."
                )
            if country == "CHN" and sector == "Agriculture":
                sub_sec = self.v2_ag_all5_preds[self.v2_ag_all5_preds["Country"] == "CHN"]
            else:
                sub_sec = self.v2_preds[
                    (self.v2_preds["Country"] == country) & (self.v2_preds["Sector"] == sector)
                ]
            if sub_sec.empty:
                raise ValueError(
                    f"No v2 comparable holdout records available for {country} / {sector}."
                )
            sel = sub_sec[sub_sec["Model"] == model].sort_values("Year")
            comparison = []
            for m in ORIGINAL_MODEL_SPECS:
                ms = sub_sec[sub_sec["Model"] == m]
                if not ms.empty:
                    comparison.append({"Model": m, **compute_subset_metrics(ms)})
            return {
                "mode": mode,
                "version": version,
                "country": country,
                "sector": sector,
                "model": model,
                "metrics": _clean_json(compute_subset_metrics(sel)),
                "records": _df_records(sel),
                "model_comparison": _clean_json(comparison),
                "coefficients": [],
            }

        # V1 original 3-country modes
        hv = self.historical_verification(
            mode=mode, country=country, sector=sector, model=model
        )
        # Identical-sample comparison across the 4 original models
        hv_all_orig = self.historical_verification(
            mode=mode, country=country, sector=sector, model="ALL"
        )
        all_df = pd.DataFrame(hv_all_orig["records"])
        comparison = []
        for m in ORIGINAL_MODEL_SPECS:
            ms = all_df[all_df["Model"] == m]
            if not ms.empty:
                comparison.append({"Model": m, **compute_subset_metrics(ms)})

        entry = self.holdout_bundle[(sector, model)]
        return {
            "mode": mode,
            "version": version,
            "country": country,
            "sector": sector,
            "model": model,
            "metrics": hv["metrics_filtered"],
            "records": hv["records"],
            "model_comparison": _clean_json(comparison),
            "coefficients": _df_records(get_model_coefficients(entry)),
        }

    def run_scenario(
        self,
        country: str,
        sector: str,
        model: str,
        target_year_label: int,
        inputs: dict[str, float],
    ) -> dict[str, Any]:
        entry = self.full_bundle[(sector, model)]
        result = predict_custom_scenario(entry, country, inputs, target_year_label=target_year_label)
        return {
            **result,
            "coefficients": _df_records(get_model_coefficients(entry)),
        }

    def get_scenario_defaults(self, country: str = "IND") -> dict[str, Any]:
        row = self.inputs_2025[self.inputs_2025["Country"] == country.upper()]
        if row.empty:
            return {}
        return _clean_json(row.iloc[0].to_dict())
