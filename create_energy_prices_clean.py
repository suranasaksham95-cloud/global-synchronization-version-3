"""Recreate energy_prices_clean.csv using the exact source and cleaning logic
from the saved GSR Colab notebook. Requires internet access to the World Bank file.
"""
from pathlib import Path
import requests
import pandas as pd

URL = (
    "https://thedocs.worldbank.org/en/doc/"
    "74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/"
    "CMO-Historical-Data-Monthly.xlsx"
)
ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "GSR_Data" / "raw"
PROCESSED = ROOT / "GSR_Data" / "processed"
RAW.mkdir(parents=True, exist_ok=True)
PROCESSED.mkdir(parents=True, exist_ok=True)
workbook_path = RAW / "world_bank_energy_prices.xlsx"
output_path = PROCESSED / "energy_prices_clean.csv"

print("Downloading World Bank Commodity Markets monthly workbook...")
r = requests.get(URL, timeout=120)
r.raise_for_status()
workbook_path.write_bytes(r.content)
print(f"Saved source workbook: {workbook_path}")

# Match the original notebook's corrected header extraction (sheet row 4;
# observations from row 6 onward), then its date and numeric cleaning.
raw = pd.read_excel(workbook_path, sheet_name="Monthly Prices", header=None)
column_names = raw.iloc[4].tolist()
column_names[0] = "period"
energy_raw = raw.iloc[6:].copy()
energy_raw.columns = column_names
energy_raw.reset_index(drop=True, inplace=True)

clean = energy_raw[
    energy_raw["period"].astype(str).str.match(r"^\d{4}M\d{2}$")
].copy()
clean["period"] = pd.to_datetime(
    clean["period"].str.replace("M", "-", regex=False), format="%Y-%m"
)
for col in clean.columns[1:]:
    clean[col] = pd.to_numeric(clean[col].replace("...", float("nan")), errors="coerce")
clean = clean.sort_values("period").reset_index(drop=True)
clean.to_csv(output_path, index=False)

print(f"Created: {output_path}")
print(f"Shape: {clean.shape}")
print(f"Date range: {clean['period'].min().date()} to {clean['period'].max().date()}")
print("This file is the cleaned 72-column commodity workbook; the six GSR market series are selected downstream.")
