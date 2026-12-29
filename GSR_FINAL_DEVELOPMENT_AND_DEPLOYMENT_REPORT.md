# GSR — Final Development and Deployment Report

**Project:** Global Synchronisation Risk (GSR) — Standalone AI Research Platform  
**Date:** 2026-12-27  
**Tagline:** *Understanding Global Energy Disruptions and Economic Vulnerability.*

---

## 1. Existing Project Audit

Before modifying any files, the workspace was audited and backed up to `backups/pre_web_platform_backup/`:

- **Preserved Original Artefacts (Untouched):**
  - `01_original_research/GLOBAL_SYNICRONIZATION_RISK_.ipynb` (182 code cells), `GSR_notebook_source_reference.py`, `data_generation/create_energy_prices_clean.py`, `.docx` research documents, and `GSR_Experimental_Evidence_Package.zip`.
  - `02_experimental_evidence/` (5 CSV metric/distribution tables, 1 schema-only row template, 4 PNG charts, 9 notebook screenshots, limitations/README notes).
  - `03_antigravity_instructions/ANTIGRAVITY_MASTER_INSTRUCTIONS.txt`.
- **Preserved Python Intelligence Engine (`src/`):**
  - `src/config.py`, `src/data_pipeline.py`, `src/energy_analytics.py`, `src/panel_builder.py`, `src/modelling.py`, `src/prediction_engine.py`, `src/report_generator.py`, `src/pipeline.py`.
- **Preserved Local Streamlit Research Interface:**
  - `app.py` and `dashboard/` (`theme.py`, `charts.py`, `pages.py`) remain intact as a local research fallback.
- **Audit Gaps Addressed in This Upgrade:**
  - Expanded country scope from 3 countries (`IND`, `JPN`, `ZAF`) to a separate 5-country (`IND`, `JPN`, `ZAF`, `CHN`, `USA`) acquisition & validation module (`src/five_country_pipeline.py`).
  - Built a standalone read-only **FastAPI** backend (`backend/`) connected directly to persisted `.joblib` scikit-learn `Ridge(alpha=1.0)` pipelines.
  - Built a standalone 10-page **Next.js 15 + React 19 + TypeScript + Tailwind CSS + Recharts** research web platform (`frontend/`).

---

## 2. Original Model Preservation

All original research specifications and safeguards remain unchanged and separately identifiable (`v1_original_3country`):

- **Six Energy Benchmarks:** Brent crude, US natural gas, European natural gas, Australian coal, South African coal, Japanese LNG (`energy_prices_clean.csv`, 803 rows × 72 cols, Jan 1960–Nov 2026; 514 common return months Feb 1984–Nov 2026).
- **Three Distinct GSR Definitions (kept separate):**
  1. Six-Market Monthly GSR Score (`0–100%`).
  2. Four-Bucket Family-Balanced Monthly Score (`Oil`, `Natural Gas`, `Coal`, `LNG`).
  3. Three-Family Annual Modelling Features (`Oil`, `Natural Gas incl. LNG`, `Coal`).
- **Leakage Safeguards:** Training-only 95th-percentile shock thresholds (first 80% of common months); strictly lagged `t-1` annual predictors; scikit-learn `Pipeline` (`SimpleImputer` + `StandardScaler` + `OneHotEncoder`) fitted on training splits only.
- **Chronological Split:** Train `2002–2017` (`n = 48` per sector), Test `2018–2024` (`n = 21` per sector, `42` total).
- **Persisted Model Registries:** 14 `.joblib` pipelines each under `outputs/models/holdout_2002_2017/` and `outputs/models/full_2002_2024/`.

---

## 3. Five-Country Data Availability (`v2_five_country`)

Authentic World Bank WDI indicators were downloaded for **India (`IND`), Japan (`JPN`), South Africa (`ZAF`), China (`CHN`), and United States (`USA`)** across **2000–2024** (`src/five_country_pipeline.py`), stored separately under `GSR_Data/raw/five_country_indicators/` and `GSR_Data/processed/five_country/`:

| Indicator | WDI Code | IND | JPN | ZAF | CHN | USA | Status |
|---|---|---|---|---|---|---|---|
| Energy imports, net (% of energy use) | `EG.IMP.CONS.ZS` | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 | Complete |
| Agriculture, value added (const LCU) | `NV.AGR.TOTL.KN` | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 | Complete |
| Manufacturing, value added (const LCU) | `NV.IND.MANF.KN` | 25/25 | 25/25 | 25/25 | **0/25** | 25/25 | **CHN Missing in WDI** |
| GDP growth (annual %) | `NY.GDP.MKTP.KD.ZG` | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 | Complete |
| CPI inflation (annual %) | `FP.CPI.TOTL.ZG` | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 | Complete |
| Energy use (kg oil eq / capita) | `EG.USE.PCAP.KG.OE` | 25/25 | 25/25 | 25/25 | 25/25 | 25/25 | Complete |
| Transportation value added | `NV.SRV.TRAN.KN` | 0/25 | 0/25 | 0/25 | 0/25 | 0/25 | **Unavailable** |

- **Honest Accounting:** Because `NV.IND.MANF.KN` has 0 observations for China in World Bank WDI (and `NV.IND.MANF.KD.ZG` also returned 0 observations), missing values were **never** fabricated. The comparable v2 multi-sector modelling panel covers **4 validated countries (`IND`, `JPN`, `USA`, `ZAF`) × 23 years = 92 rows** (`2002–2024`; 64 train, 28 test per sector = **56 holdout records**). Separately, **Agriculture-only** evaluation covers **all 5 countries (`CHN`, `IND`, `JPN`, `USA`, `ZAF`) × 23 years = 115 rows** (80 train, 35 test; `Baseline` MAE = `3.46914`). Requests for `CHN / Manufacturing` return an explicit HTTP 400 explanation.

---

## 4. Actual Experimental Results

### A. v1 Original Three-Country Reproducibility (`2018–2024`, n = 42)
| Model | Recomputed MAE | Saved Evidence MAE | Recomputed RMSE | Saved Evidence RMSE |
|---|---:|---:|---:|---:|
| `Baseline` | **4.15191** | 4.15191 | 5.62400 | 5.62400 |
| `Exposure_Aware` | 4.16293 | 4.16293 | **5.58270** | 5.58270 |
| `Synchronisation_Aware` | 4.73937 | 4.73937 | 6.18439 | 6.18439 |
| `Family_Aware` | 4.98152 | 4.98152 | 6.74059 | 6.74059 |

### B. v1 Chronological Backtests & Extensions
- **Expanding-Window Backtest (`2013–2024`, n = 72):** `Baseline` (`MAE = 4.0021`) beats `Exposure_Aware` (`4.2217`), `Synchronisation_Aware` (`4.3021`), and `Family_Aware` (`4.4778`).
- **Rolling 10-Year Backtest (`2012–2024`, n = 78):** `Baseline` (`MAE = 3.9800`) beats `Synchronisation_Aware` (`4.8129`), `Exposure_Aware` (`4.9716`), and `Family_Aware` (`4.9809`).

### C. v2 Expanded Comparable Panel (`IND`, `JPN`, `USA`, `ZAF`, `2018–2024`, n = 56)
| Model | MAE | RMSE | Mean Error | R² |
|---|---:|---:|---:|---:|
| `Baseline` | **3.94904** | **5.25954** | -0.96988 | +0.0410 |
| `Family_Aware` | 4.06532 | 5.42111 | -0.54664 | -0.0189 |
| `Exposure_Aware` | 4.09922 | 5.41782 | -1.15616 | -0.0176 |
| `Synchronisation_Aware` | 4.93501 | 6.20562 | -0.32325 | -0.3351 |

**Key Empirical Finding:** Across both v1 and v2, simpler `Baseline` Ridge regression achieves the lowest overall MAE; synchronisation and energy-family features do not beat `Baseline` overall.

---

## 5. Frontend Implementation (`frontend/`)

Built with **Next.js 15.5**, **React 19**, **TypeScript**, **Tailwind CSS**, **Recharts**, and **Lucide React** in a deep-navy & crisp light-surface institutional research theme (`NEXT_PUBLIC_API_URL` environment-configured):

1. `/` — Landing Page (Hero, live KPIs, problem/objective, 6 benchmarks, 5-country cards, 4 model specs)
2. `/dashboard` — Global Intelligence Dashboard (GSR monthly time series + v1 vs v2 MAE/RMSE comparisons)
3. `/energy` — Energy Market Intelligence (interactive benchmark toggles, year filter, indexed prices, rolling volatility, training-only thresholds)
4. `/synchronisation` — Synchronisation Intelligence (shock distribution, Jaccard heatmap, lag 0–3 correlation explorer with non-causation banner)
5. `/countries` — Five-Country Risk Analysis (interactive selector for IND, JPN, ZAF, CHN, USA with coverage badges and growth/dependency charts)
6. `/sectors` — Sector Vulnerability (Agriculture vs Manufacturing comparisons + explicit Transportation unavailability notice)
7. `/predict` — AI Prediction Laboratory (live `POST /api/predict` & `POST /api/analyse-scenario`, model comparison, standardized coefficients, 2025 observed-input estimate, custom scenario form)
8. `/verification` — Historical Verification (fixed holdout, expanding backtest, rolling backtest, v2 holdout)
9. `/uncertainty` — Uncertainty & Risk Analysis (empirical P10–P90 residual hit rates, expanding vs rolling sensitivity, explicit limitations)
10. `/evidence` — Research Evidence & Documentation (searchable catalog & authenticated allowlist downloads for 30 CSV/MD/PNG/ZIP files)

---

## 6. Backend Implementation & API Endpoints (`backend/`)

Built with **FastAPI** + **Pydantic v2** (`backend/main.py`, `backend/api/schemas.py`, `backend/services/gsr_service.py`):

- **Security & Public Access Controls:** Env-configured CORS (`GSR_ALLOWED_ORIGINS`), per-IP sliding-window rate limiter (`120 req/min`), security response headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), strict allowlist file downloads (blocking path traversal), and read-only public access (no anonymous training or dataset mutation).
- **Endpoints:**
  - `GET /api/health`
  - `GET /api/overview`
  - `GET /api/energy-markets`
  - `GET /api/synchronisation?lag=1&scope=train`
  - `GET /api/countries` and `GET /api/countries/{country}`
  - `GET /api/sectors`
  - `GET /api/models`
  - `GET /api/evaluation`
  - `GET /api/historical-verification`
  - `GET /api/uncertainty`
  - `GET /api/evidence` and `GET /api/evidence/download/{file_id}`
  - `GET /api/scenario-defaults/{country}`
  - `POST /api/predict`
  - `POST /api/analyse-scenario`

---

## 7. Testing Performed (Verified Results)

1. **Core ML & API Pytest Suite (`pytest tests/test_pipeline.py backend/tests/test_api.py -v`):**
   - **15 / 15 passed** in 8.55s: data integrity, zero-leakage threshold checks, 3 distinct GSR definitions, v1 exact evidence reproduction (`≤ 5e-6`), 24 country–sector–model persistence checks, API health/security headers, 5-country & China Manufacturing 400 guard, Transportation exclusion, live `POST /api/predict` & `POST /api/analyse-scenario`, and path-traversal-safe evidence downloads.
2. **Next.js Production Build (`npx tsc --noEmit` + `npm run build`):**
   - Compiled cleanly with **0 TypeScript/lint errors**; all 13 static/app routes built cleanly.
3. **Live Full-Stack Integration Test (Uvicorn `:8000` + Next.js `:3000`):**
   - All **10 frontend routes** returned **HTTP 200**.
   - Verified CORS `Access-Control-Allow-Origin: http://localhost:3000`.
   - Verified live `POST /api/predict` (`USA / Manufacturing / Family_Aware / v2_five_country`) returned `n = 7, MAE = 2.444449`.

---

## 8. Remaining Limitations

- **China Manufacturing (`NV.IND.MANF.KN`)** has 0 observations in World Bank WDI (2000–2024); China is excluded from comparable multi-sector Manufacturing modelling unless an alternative verified constant-price source is later integrated.
- **Transportation (`NV.SRV.TRAN.KN`)** has 0 observations across all five countries in World Bank WDI and remains unvalidated.
- **Small sample size (`n = 69` in v1; `n = 92` in v2)** limits statistical power and complex feature generalization.
- **Uncalibrated uncertainty intervals:** P10–P90 bands are empirical training-residual spreads (~62%–69% holdout hit rates), not calibrated probabilistic confidence intervals.
- **Realized 2025+ macro targets:** World Bank WDI actuals for 2025 are not yet published; 2025 outputs are out-of-sample estimates from observed 2024 inputs, and 2026+ scenarios rely on user assumptions.

---

## 9. Deployment Requirements & Manual Actions Needed

Deployment configs (`render.yaml`, `frontend/vercel.json`, `.gitignore`, `.env.example`, and `deployment/DEPLOYMENT_GUIDE.md`) are ready. Because external GitHub/Render/Vercel publishing requires your personal account authentication and explicit approval, complete these final manual steps:

1. **Create a GitHub repository** (e.g., `gsr-intelligence`) and push the cleaned project (excluding `node_modules/`, `.next/`, `.env`, `backups/`, and `*.zip` per `.gitignore`).
2. **Deploy Backend on Render:** Create a Web Service from the GitHub repo (uses `render.yaml`, health check `/api/health`, `pip install -r backend/requirements.txt`, `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`).
3. **Deploy Frontend on Vercel:** Import the same GitHub repo with **Root Directory = `frontend`** and set `NEXT_PUBLIC_API_URL` to your Render URL.
4. **Update CORS on Render:** Set `GSR_ALLOWED_ORIGINS` to your exact Vercel URL (`https://<your-app>.vercel.app`) and redeploy Render.
