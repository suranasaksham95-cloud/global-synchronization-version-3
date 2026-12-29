# GSR Intelligence v3.0 — Data Processing Documentation

**Generated:** 2026-12-29 01:59 UTC
**Storage Separation:** Raw files remain unchanged under `data/raw/` and `GSR_Data/raw/`. Processed files are under `data/processed/` and `GSR_Data/processed/`. Auditable evidence tables are under `data/evidence/` and `outputs/evidence_exports/`.

## 1. Authentic Institutional Sources

- **World Bank Commodity Markets (Pink Sheet):** Monthly nominal commodity prices (`1960–2026`).
- **World Bank WDI / National Accounts:** `NV.AGR.TOTL.KN`, `NV.AGR.TOTL.ZS`, `NV.IND.MANF.KN`, `NV.IND.MANF.ZS`, `NV.SRV.TRAN.KN` (`0/125`, unavailable).
- **International Civil Aviation Organization (ICAO via WDI):** `IS.AIR.PSGR`, `IS.AIR.GOOD.MT.K1`.
- **International Energy Agency (IEA via WDI):** `EG.IMP.CONS.ZS`, `EG.USE.ELEC.KH.PC`, `EG.ELC.RNEW.ZS`.
- **International Telecommunication Union (ITU via WDI):** `IT.NET.USER.ZS`, `IT.CEL.SETS.P2`.

## 2. Missing Data & Integrity Policy

- Missing historical records are **never** interpolated, extrapolated, forward-filled, or replaced with synthetic values.
- `NV.SRV.TRAN.KN` returned `0/125` observations; Transportation is analysed descriptively using ICAO air passenger/freight series (`IS.AIR.PSGR`, `IS.AIR.GOOD.MT.K1`), and clearly separated from the original Agriculture/Manufacturing Ridge modelling track.
- `NV.IND.MANF.KN` returned `0/25` observations for China (`CHN`); China Manufacturing constant-LCU modelling is excluded, while `NV.IND.MANF.ZS` (`% of GDP`, `21/25` yrs) provides transparent descriptive context.

## 3. Shock Distribution Audit Reconciliation (`409` vs `374`)

- **Original Notebook Step 17 (`0=409, 1=67, 2=29, 3=6, 4=2, 5=1`):** Computed 95th-percentile thresholds across the **full 514-month sample** (`1984-02` to `2026-11`).
- **Leakage-Safe Pipeline (`0=374, 1=82, 2=36, 3=17, 4=4, 5=1`):** Fits 95th-percentile thresholds strictly on the **first 80% training split** (`411` months, `1984-02` to `2018-04`) and evaluates across all 514 months. Post-2018 European gas, LNG, and coal volatility drives the higher exceedance counts in the test split.

## 4. Transformation Traceability

1. Monthly energy prices → `pct_change() * 100` → training-only `q95` exceedance flags (`0/1`) → Six-Market GSR (`sum/6*100`) & family scores (`Oil /1`, `Natural Gas /3`, `Coal /2`).
2. Monthly flags → annual shock counts lagged by `t - 1` → merged with annual World Bank sector YoY % growth (`2002–2024`).
3. Ridge(`alpha=1.0`) pipelines fit strictly on `2002–2017` and evaluate out-of-sample on `2018–2024`.
