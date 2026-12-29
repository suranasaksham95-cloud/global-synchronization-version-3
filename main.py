"""FastAPI backend server for the GSR Intelligence research platform.

Connects the standalone Next.js frontend to the preserved Python GSR ML engine,
persisted Ridge pipelines (.joblib), v1 original 3-country evidence, and v2
5-country expansion data. Strictly read-only for public visitors.

Run locally:
    python -m uvicorn backend.main:app --reload --port 8000
"""

from __future__ import annotations

import os
import time
from collections import defaultdict, deque
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse

from backend.api.schemas import PredictionRequest, ScenarioRequest
from backend.services.gsr_service import GSRService

app = FastAPI(
    title="GSR Intelligence API",
    description=(
        "Read-only research API serving Global Synchronisation Risk (GSR) energy-market "
        "analytics, authentic World Bank economic indicators, reproducible Ridge models, "
        "chronological backtests, scenario inference, and downloadable evidence."
    ),
    version="2.0.0",
)

# Restrict CORS via environment variable
_allowed_env = os.getenv(
    "GSR_ALLOWED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000",
)
ALLOWED_ORIGINS = [o.strip() for o in _allowed_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

# Simple in-memory per-IP rate limiter
RATE_LIMIT_PER_MIN = int(os.getenv("GSR_RATE_LIMIT_PER_MINUTE", "120"))
_rate_buckets: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host if request.client else "unknown"
    now = time.time()
    bucket = _rate_buckets[client_ip]
    while bucket and (now - bucket[0] > 60.0):
        bucket.popleft()
    if len(bucket) >= RATE_LIMIT_PER_MIN:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Please retry shortly."},
        )
    bucket.append(now)

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# Load read-only service & persisted models once at startup
service = GSRService()


@app.get("/api/health")
def health():
    return service.health()


@app.get("/api/overview")
def overview():
    return service.overview()


@app.get("/api/energy-markets")
def energy_markets():
    return service.energy_markets()


@app.get("/api/synchronisation")
def synchronisation(
    lag: int = Query(default=1, ge=0, le=3),
    scope: Literal["train", "full"] = Query(default="train"),
):
    return service.synchronisation(lag=lag, scope=scope)


@app.get("/api/countries")
def countries():
    return service.countries_list()


@app.get("/api/countries/{country}")
def country_detail(country: str):
    data = service.country_detail(country)
    if data is None:
        raise HTTPException(
            status_code=404,
            detail=f"Unsupported country '{country}'. Supported codes: IND, JPN, ZAF, CHN, USA.",
        )
    return data


@app.get("/api/sectors")
def sectors():
    return service.sectors()


@app.get("/api/models")
def models():
    return service.models_catalog()


@app.get("/api/evaluation")
def evaluation():
    return service.evaluation()


@app.get("/api/historical-verification")
def historical_verification(
    mode: Literal[
        "holdout_2018_2024",
        "expanding_backtest_2013_2024",
        "rolling_backtest_2012_2024",
        "v2_holdout_2018_2024",
    ] = Query(default="holdout_2018_2024"),
    country: str = Query(default="ALL"),
    sector: str = Query(default="ALL"),
    model: str = Query(default="ALL"),
):
    return service.historical_verification(
        mode=mode, country=country, sector=sector, model=model
    )


@app.get("/api/uncertainty")
def uncertainty():
    return service.uncertainty()


@app.get("/api/evidence")
def evidence():
    return {"files": service.get_public_evidence_list()}


@app.get("/api/evidence/download/{file_id}")
def download_evidence(file_id: str):
    item = service.resolve_evidence_file(file_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Requested evidence file not found.")
    return FileResponse(
        path=str(item["_path"]),
        media_type=item["media_type"],
        filename=item["filename"],
    )


@app.get("/api/scenario-defaults/{country}")
def scenario_defaults(country: str):
    if country.upper() not in ("IND", "JPN", "ZAF"):
        raise HTTPException(
            status_code=400,
            detail="Observed 2024 scenario defaults are available for IND, JPN, ZAF.",
        )
    return {"country": country.upper(), "defaults": service.get_scenario_defaults(country)}


@app.post("/api/predict")
def predict(req: PredictionRequest):
    try:
        return service.run_prediction(
            country=req.country,
            sector=req.sector,
            model=req.model,
            version=req.version,
            mode=req.mode,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Requested model not found: {exc}") from exc


@app.post("/api/analyse-scenario")
def analyse_scenario(req: ScenarioRequest):
    try:
        return service.run_scenario(
            country=req.country,
            sector=req.sector,
            model=req.model,
            target_year_label=req.target_year_label,
            inputs=req.inputs,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Requested model not found: {exc}") from exc
