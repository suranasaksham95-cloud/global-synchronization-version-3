"""Automated FastAPI backend test suite for GSR Intelligence."""

from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.main import app  # noqa: E402

client = TestClient(app)


def test_health_and_security_headers():
    r = client.get("/api/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["models_loaded_holdout"] == 14
    assert body["models_loaded_full"] == 14
    assert body["energy_rows"] == 803
    assert body["v1_panel_rows"] == 69
    assert body["v2_panel_rows"] == 92
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"


def test_overview_and_evaluation_reproducibility():
    ov = client.get("/api/overview")
    assert ov.status_code == 200
    data = ov.json()
    assert data["kpis"]["max_evidence_mae_delta"] < 1e-4

    ev = client.get("/api/evaluation")
    assert ev.status_code == 200
    ev_data = ev.json()
    assert len(ev_data["v1_overall_vs_saved"]) == 4
    assert len(ev_data["v2_overall"]) == 4
    # Confirm Baseline still beats advanced models in v1
    v1_map = {x["Model"]: x["MAE"] for x in ev_data["v1_overall_vs_saved"]}
    assert v1_map["Baseline"] < v1_map["Synchronisation_Aware"]
    assert v1_map["Baseline"] < v1_map["Family_Aware"]


def test_energy_and_synchronisation_endpoints():
    em = client.get("/api/energy-markets")
    assert em.status_code == 200
    assert len(em.json()["benchmarks"]) == 6
    assert len(em.json()["timeseries"]) == 514

    sy = client.get("/api/synchronisation?lag=1&scope=train")
    assert sy.status_code == 200
    assert "causation" in sy.json()["caution"].lower()
    assert len(sy.json()["jaccard_matrix"]) == 6


def test_five_countries_and_china_honesty():
    cs = client.get("/api/countries")
    assert cs.status_code == 200
    codes = {c["code"] for c in cs.json()["countries"]}
    assert codes == {"IND", "JPN", "ZAF", "CHN", "USA"}

    chn = client.get("/api/countries/CHN")
    assert chn.status_code == 200
    assert chn.json()["summary"]["coverage_years"]["Manufacturing"] == 0
    assert chn.json()["summary"]["coverage_years"]["Agriculture"] == 25

    bad = client.get("/api/countries/ZZZ")
    assert bad.status_code == 404


def test_sectors_transportation_excluded():
    sec = client.get("/api/sectors")
    assert sec.status_code == 200
    by_name = {s["name"]: s for s in sec.json()["sectors"]}
    assert by_name["Agriculture"]["validated_v1"] is True
    assert by_name["Manufacturing"]["validated_v1"] is True
    assert by_name["Transportation"]["validated_v1"] is False


def test_predict_and_scenario_endpoints():
    # Valid v1 holdout prediction
    r = client.post(
        "/api/predict",
        json={
            "country": "IND",
            "sector": "Agriculture",
            "model": "Baseline",
            "version": "v1_original_3country",
            "mode": "holdout_2018_2024",
        },
    )
    assert r.status_code == 200
    assert len(r.json()["records"]) == 7

    # Valid v2 USA prediction
    r_usa = client.post(
        "/api/predict",
        json={
            "country": "USA",
            "sector": "Manufacturing",
            "model": "Family_Aware",
            "version": "v2_five_country",
            "mode": "holdout_2018_2024",
        },
    )
    assert r_usa.status_code == 200
    assert len(r_usa.json()["records"]) == 7

    # Valid v2 China Agriculture prediction (5-country Agriculture panel)
    r_chn_ag = client.post(
        "/api/predict",
        json={
            "country": "CHN",
            "sector": "Agriculture",
            "model": "Baseline",
            "version": "v2_five_country",
            "mode": "holdout_2018_2024",
        },
    )
    assert r_chn_ag.status_code == 200
    assert len(r_chn_ag.json()["records"]) == 7

    # Unsupported China Manufacturing MUST return honest 400 error
    r_chn = client.post(
        "/api/predict",
        json={
            "country": "CHN",
            "sector": "Manufacturing",
            "model": "Baseline",
            "version": "v2_five_country",
            "mode": "holdout_2018_2024",
        },
    )
    assert r_chn.status_code == 400
    assert "unavailable" in r_chn.json()["detail"].lower()

    # Extension model on v2 must return clean 400 error
    r_ext_v2 = client.post(
        "/api/predict",
        json={
            "country": "USA",
            "sector": "Agriculture",
            "model": "Ext_Volatility_Aware",
            "version": "v2_five_country",
            "mode": "holdout_2018_2024",
        },
    )
    assert r_ext_v2.status_code == 400

    # Custom scenario endpoint
    defs = client.get("/api/scenario-defaults/JPN").json()["defaults"]
    sc = client.post(
        "/api/analyse-scenario",
        json={
            "country": "JPN",
            "sector": "Manufacturing",
            "model": "Synchronisation_Aware",
            "target_year_label": 2026,
            "inputs": {
                "Previous_Manufacturing_Growth": defs["Previous_Manufacturing_Growth"],
                "Previous_Energy_Dependency": defs["Previous_Energy_Dependency"],
                "Previous_Year_Shocks": 18.0,
                "Previous_Year_Multi_Shocks": 6.0,
                "Previous_Year_Average_Shocks": 1.5,
            },
        },
    )
    assert sc.status_code == 200
    assert isinstance(sc.json()["Predicted_Growth"], (int, float))


def test_evidence_catalog_and_download():
    ev = client.get("/api/evidence")
    assert ev.status_code == 200
    files = ev.json()["files"]
    assert len(files) >= 20

    dl = client.get("/api/evidence/download/v1_overall_vs_saved")
    assert dl.status_code == 200
    assert "Baseline" in dl.text

    # Arbitrary path traversal must 404
    bad = client.get("/api/evidence/download/../../main.py")
    assert bad.status_code == 404
