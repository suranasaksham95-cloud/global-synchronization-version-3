# GSR Intelligence — Streamlit Community Cloud Deployment Guide (EMERGE 2027)

This guide explains how to deploy the upgraded five-country **GSR Intelligence** Streamlit application (`app.py`) to **Streamlit Community Cloud** cleanly and safely.

---

## 1. Repository Checklist (Before Uploading to GitHub)

Confirm these files and folders are present at your repository root:

- `app.py` *(Streamlit entry-point)*
- `requirements.txt` *(Python dependencies: pandas, numpy, openpyxl, requests, scikit-learn, scipy, joblib, matplotlib, streamlit, plotly, pytest)*
- `.streamlit/config.toml` *(Light institutional theme & headless settings)*
- `src/` *(Core data, energy, panel, modelling, prediction, report & five-country pipelines)*
- `dashboard/` *(`theme.py`, `charts.py`, `pages.py`)*
- `GSR_Data/processed/` *(Cleaned `energy_prices_clean.csv`, v1 WDI tables, and `five_country/` CSVs)*
- `02_experimental_evidence/` *(Read-only saved original evidence CSVs for live verification)*
- `outputs/` *(Persisted `.joblib` models, static charts, CSV exports & Markdown reports)*

Confirm `.gitignore` excludes `.env`, `backups/`, `frontend/node_modules/`, `frontend/.next/`, `__pycache__/`, and `*.zip`.

---

## 2. Running Locally

```powershell
python -m pip install -r requirements.txt
python -m pytest tests/test_pipeline.py -v
streamlit run app.py
```

*(If running on this Windows machine where `python` points to the Microsoft Store alias, use `& "C:\Users\Saksham\AppData\Local\Python\pythoncore-3.14-64\python.exe" -m streamlit run app.py`.)*

---

## 3. Deploying to Streamlit Community Cloud

1. Push this repository to a **GitHub** repository (public or private).
2. Sign in to **[share.streamlit.io](https://share.streamlit.io/)** with your GitHub account.
3. Click **Create app** → **Deploy a public app from GitHub** (or select your private repo).
4. Configure the deployment settings:
   - **Repository:** `<your-username>/<your-gsr-repo>`
   - **Branch:** `main`
   - **Main file path:** `app.py`
   - **Python version (Advanced settings):** `3.12` (recommended for prebuilt wheels)
5. No API keys or Secrets are required because all World Bank datasets and persisted Ridge models are loaded from relative paths inside `GSR_Data/processed/` and `outputs/`.
6. Click **Deploy** — Streamlit Cloud will install `requirements.txt`, start `app.py`, and provide a permanent public URL to share with EMERGE 2027 conference observers.

---

## 4. Verification After Deployment

Verify all 8 sections on the live URL:
1. **Research Overview:** Check 5-country coverage table and v1 Baseline MAE (`4.152 pp`, audit delta `0.000004`).
2. **Global Energy Intelligence:** Toggle all 6 energy benchmarks and adjust the year slider.
3. **Synchronisation Analysis:** Inspect Jaccard heatmap and lagged correlations (`0–3` months).
4. **Five-Country Risk Analysis:** Switch across India, Japan, South Africa, United States, and China (verify `CHN` displays `0/25` Manufacturing honestly).
5. **AI Model Laboratory:** Test `v1 Original`, `v2 Comparable 4-Country`, and `v2 Five-Country Agriculture` (`CHN` Agriculture works; `CHN` Manufacturing displays clean unavailable notice).
6. **Historical Verification:** Compare v1 recomputed metrics against saved evidence, v2 4-country & 5-country Agriculture results, and expanding/rolling backtests.
7. **Uncertainty Analysis:** Inspect uncalibrated P10–P90 band coverage and coal-exclusion sensitivity.
8. **Research Evidence:** View metadata tables, Markdown reports, PNG charts, and test CSV downloads.
