# GSR — Global Synchronisation Risk Intelligence Platform

**Tagline:** *Understanding Global Energy Disruptions and Economic Vulnerability.*

A standalone, full-stack AI research intelligence website (`Next.js` + `FastAPI`) and local research workbench (`Streamlit`) built around the preserved **Global Synchronisation Risk (GSR)** Python machine-learning pipeline.

## Key Scientific & Preservation Principles

- **Original research preserved read-only:** `01_original_research/`, `02_experimental_evidence/`, and `03_antigravity_instructions/` are untouched.
- **No synthetic or fabricated data:** All values come directly from the official World Bank Commodity Markets monthly workbook (`energy_prices_clean.csv`, 803×72) and the World Bank WDI API.
- **Versioned country studies:**
  - **v1 Original Core (preserved separately):** India (`IND`), Japan (`JPN`), South Africa (`ZAF`), 2002–2024 (69 rows; chronological split `<= 2017` train, `>= 2018` test, n = 42 sector records).
  - **v2 Five-Country Expansion:** India, Japan, South Africa, China (`CHN`), United States (`USA`), 2000–2024. China has complete World Bank coverage for Energy Dependency, Agriculture, GDP, CPI, and Energy Use/Capita, but `NV.IND.MANF.KN` (Manufacturing constant LCU) has 0 observations in WDI — reported honestly and excluded from the comparable 4-country multi-sector panel (`IND`, `JPN`, `USA`, `ZAF`; 92 rows, 56 holdout records).
- **Exact reproducibility:** Recomputes all four original `Ridge(alpha=1.0)` configurations (`Baseline`, `Exposure_Aware`, `Synchronisation_Aware`, `Family_Aware`) within ≤ 5×10⁻⁶ of the saved experimental evidence CSVs.
- **Honest empirical findings:** Neither `Synchronisation_Aware` nor `Family_Aware` beat `Baseline` overall in v1 or v2.
- **Scope boundaries:** `Transportation` (`NV.SRV.TRAN.KN`) returned 0 observations from the World Bank API and is not modelled or claimed validated. Correlations do not prove causation. Residual P10–P90 bands are explicitly labelled **uncalibrated empirical residual intervals**.

## Architecture

```text
frontend/                       # Next.js 15 + React 19 + TypeScript + Tailwind + Recharts (10 pages)
backend/                        # FastAPI + Pydantic v2 read-only ML API + tests
src/                            # Core Python GSR data, energy, panel, modelling & 5-country pipelines
dashboard/ & app.py             # Preserved local Streamlit research fallback interface
GSR_Data/                       # Raw downloads & separated processed datasets (v1 & v2)
outputs/                        # Persisted .joblib models, CSV exports, PNG charts & Markdown reports
deployment/DEPLOYMENT_GUIDE.md  # GitHub + Render + Vercel deployment guide
tests/                          # Core ML pipeline pytest suite
```

## Quick Start

### 1. FastAPI Backend (`http://localhost:8000`)
```powershell
python -m pip install -r backend/requirements.txt
python -m uvicorn backend.main:app --reload --port 8000
```

### 2. Next.js Frontend (`http://localhost:3000`)
```powershell
cd frontend
copy .env.example .env.local
npm install
npm run dev
```

### 3. Local Streamlit Research Interface (Preserved Fallback)
```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

### 4. Run Automated Verification Suites
```powershell
python -m pytest tests/test_pipeline.py backend/tests/test_api.py -v
```

## Reproduced Holdout Results vs Saved Evidence (v1: 2018–2024, n = 42)

| Model | Recomputed MAE | Saved Evidence MAE | Recomputed RMSE | Saved Evidence RMSE |
|---|---:|---:|---:|---:|
| `Baseline` | 4.15191 | 4.15191 | 5.62400 | 5.62400 |
| `Exposure_Aware` | 4.16293 | 4.16293 | 5.58270 | 5.58270 |
| `Synchronisation_Aware` | 4.73937 | 4.73937 | 6.18439 | 6.18439 |
| `Family_Aware` | 4.98152 | 4.98152 | 6.74059 | 6.74059 |

See [deployment/DEPLOYMENT_GUIDE.md](deployment/DEPLOYMENT_GUIDE.md) for permanent public hosting on **GitHub + Render + Vercel**.
