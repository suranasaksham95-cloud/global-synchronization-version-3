"""Strict Pydantic v2 schemas for the GSR FastAPI backend."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


SupportedCountry = Literal["IND", "JPN", "ZAF", "CHN", "USA"]
OriginalCountry = Literal["IND", "JPN", "ZAF"]
EvaluatedSector = Literal["Agriculture", "Manufacturing"]
ModelName = Literal[
    "Baseline",
    "Exposure_Aware",
    "Synchronisation_Aware",
    "Family_Aware",
    "Ext_Volatility_Aware",
    "Ext_Persistence_Aware",
    "Ext_Cooccurrence_4Bucket",
]
VersionScope = Literal["v1_original_3country", "v2_five_country"]


class PredictionRequest(BaseModel):
    """Request historical or observed-2024 → 2025 model output (no invented data)."""

    model_config = ConfigDict(extra="forbid")

    country: SupportedCountry = Field(default="IND")
    sector: EvaluatedSector = Field(default="Agriculture")
    model: ModelName = Field(default="Baseline")
    version: VersionScope = Field(default="v1_original_3country")
    mode: Literal[
        "holdout_2018_2024",
        "expanding_backtest_2013_2024",
        "rolling_backtest_2012_2024",
        "estimate_2025_observed_2024",
    ] = Field(default="holdout_2018_2024")


class ScenarioRequest(BaseModel):
    """Explicit user-assumed lagged inputs for custom stress-scenario analysis."""

    model_config = ConfigDict(extra="forbid")

    country: OriginalCountry = Field(default="IND")
    sector: EvaluatedSector = Field(default="Manufacturing")
    model: ModelName = Field(default="Synchronisation_Aware")
    target_year_label: int = Field(default=2026, ge=2025, le=2035)
    inputs: dict[str, float] = Field(
        ...,
        description="Explicit prior-year feature values keyed by exact feature name.",
    )
