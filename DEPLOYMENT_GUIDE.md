# GSR — Standalone Website Deployment Guide

This guide walks through deploying the **GSR — Global Synchronisation Risk** full-stack platform permanently to **GitHub + Render (FastAPI backend) + Vercel (Next.js frontend)** without exposing private files or breaking datasets/models.

---

## Architecture Overview

- **Frontend (`frontend/`):** Next.js 15 + React 19 + TypeScript + Tailwind CSS + Recharts. Deployed on **Vercel** (Root Directory: `frontend`).
- **Backend (`backend/` + `src/`):** FastAPI + Scikit-learn + Pandas + persisted `.joblib` Ridge pipelines. Deployed on **Render** (from repository root).
- **Datasets & Persisted Models (`GSR_Data/processed/`, `outputs/`):** Committed cleanly to the repository (~2.5 MB total, well under GitHub's 100 MB per-file limit) or optionally mounted on a persistent Render disk so predictions never retrain silently at runtime.

---

## 1. Repository Setup (GitHub)

1. Verify `.gitignore` excludes `frontend/node_modules/`, `frontend/.next/`, `.env`, `backups/`, and `*.zip`.
2. Verify `GSR_Data/processed/` (~375 KB) and `outputs/` (~1.1 MB) are present so the backend has all CSVs, `.joblib` models, reports, and charts.
3. Exclude `GSR_Data/raw/` (~3+ MB raw Excel/JSON caches) if you prefer a leaner repo, or keep it for raw provenance.
4. Create a new GitHub repository (e.g., `gsr-intelligence`) and push:
   ```bash
   git init
   git add .
   git commit -m "Initial GSR standalone AI research platform"
   git branch -M main
   git remote add origin https://github.com/<your-username>/gsr-intelligence.git
   git push -u origin main
   ```

---

## 2. Backend Deployment (Render)

1. Sign in at [render.com](https://render.com) → **New +** → **Web Service** → connect your `gsr-intelligence` GitHub repository.
2. Render automatically reads `render.yaml`, or enter manually:
   - **Root Directory:** *(leave blank / repo root)*
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r backend/requirements.txt`
   - **Start Command:** `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path:** `/api/health`
3. Set Environment Variables on Render:
   - `GSR_DATA_ROOT=.`
   - `GSR_ENV=production`
   - `GSR_RATE_LIMIT_PER_MINUTE=120`
   - `GSR_ALLOWED_ORIGINS=https://<your-vercel-app>.vercel.app` *(update immediately after Step 3)*
4. Deploy and copy your Render public URL, e.g. `https://gsr-intelligence-api.onrender.com`.

### Dataset & Model Persistence Strategy
- Because `outputs/models/**/*.joblib` (~115 KB total) and `GSR_Data/processed/*.csv` (~375 KB total) are read-only and small, committing them in Git makes every Render rebuild deterministic without relying on ephemeral `/tmp` writes.
- If you later expand to multi-gigabyte datasets or retraining pipelines, attach a **Render Persistent Disk** mounted at `/var/data/gsr` and set `GSR_DATA_ROOT=/var/data/gsr`.

---

## 3. Frontend Deployment (Vercel)

1. Sign in at [vercel.com](https://vercel.com) → **Add New Project** → import `gsr-intelligence`.
2. **Important:** Set **Root Directory** to `frontend`.
3. Add Environment Variable:
   - `NEXT_PUBLIC_API_URL` = `https://gsr-intelligence-api.onrender.com` *(your exact Render URL, no trailing slash)*
4. Click **Deploy**.
5. Copy your Vercel production URL (e.g. `https://gsr-intelligence.vercel.app`).

---

## 4. CORS & Final Verification

1. Return to Render → **Environment** → update `GSR_ALLOWED_ORIGINS` to your exact Vercel URL (`https://gsr-intelligence.vercel.app`). If testing locally too, separate with commas:
   `https://gsr-intelligence.vercel.app,http://localhost:3000`
2. Save & redeploy Render.
3. Verify endpoints and live UI:
   - `GET https://gsr-intelligence-api.onrender.com/api/health` → `{"status":"ok", "models_loaded_holdout":14, ...}`
   - Open your Vercel URL and verify:
     - Home KPIs load dynamically (no `—` placeholders).
     - `/countries` shows all 5 countries and the honest China Manufacturing note.
     - `/predict` runs live `POST /api/predict` and `POST /api/analyse-scenario`.
     - `/evidence` downloads CSV/MD/PNG files cleanly.

---

## 5. Local Development Commands

**Backend:**
```powershell
python -m uvicorn backend.main:app --reload --port 8000
```

**Frontend (in a second terminal):**
```powershell
cd frontend
copy .env.example .env.local
npm install
npm run dev
```

**Local Streamlit Research Fallback (preserved):**
```powershell
streamlit run app.py
```
