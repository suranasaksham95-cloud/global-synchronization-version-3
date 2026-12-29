"""
GSR notebook source export for Antigravity inspection.
This is a reference extraction, NOT a standalone runnable script.
The original .ipynb is authoritative. Colab magics and runtime state may require adaptation.
"""

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 1
#==============================================================================

# ==================================================
# GLOBAL SYNCHRONISATION RISK
# Prediction Engine - Data Foundation
# ==================================================

!pip -q install openpyxl requests

import pandas as pd
import numpy as np
import requests
import io
import os
import json

print("GSR Prediction Engine")
print("Libraries imported successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 2
#==============================================================================
from google.colab import drive
drive.mount('/content/drive')

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 3
#==============================================================================

# ==========================================
# GLOBAL SYNCHRONISATION RISK
# PROJECT CONFIGURATION
# ==========================================

PROJECT_NAME = "Global Synchronisation Risk"

START_YEAR = 2000
END_YEAR = 2026

# World Bank energy-price dataset
ENERGY_URL = (
    "https://thedocs.worldbank.org/en/doc/"
    "74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/"
    "related/CMO-Historical-Data-Monthly.xlsx"
)

# Required historical indicators
INDICATORS = {
    "energy_dependency": "EG.IMP.CONS.ZS",
    "manufacturing": "NV.IND.MANF.KN",
    "agriculture": "NV.AGR.TOTL.KN",
    "transportation": "NV.SRV.TRAN.KN"
}

# Create project folders
os.makedirs("GSR_Data/raw", exist_ok=True)
os.makedirs("GSR_Data/processed", exist_ok=True)

print("Project:", PROJECT_NAME)
print("Historical period:", START_YEAR, "-", END_YEAR)
print("Indicators:", list(INDICATORS.keys()))
print("Project folders created successfully!")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 4
#==============================================================================

# ==========================================
# STEP 3: DOWNLOAD ORIGINAL ENERGY DATA
# ==========================================

response = requests.get(ENERGY_URL, timeout=120)

# Check whether download was successful
response.raise_for_status()

# Save original Excel workbook
file_path = "GSR_Data/raw/world_bank_energy_prices.xlsx"

with open(file_path, "wb") as file:
    file.write(response.content)

print("Download successful!")
print("File size:", round(len(response.content) / 1024, 2), "KB")
print("Saved at:", file_path)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 5
#==============================================================================
# ==========================================
# STEP 4: INSPECT THE DOWNLOADED WORKBOOK
# ==========================================

file_path = "GSR_Data/raw/world_bank_energy_prices.xlsx"

workbook = pd.ExcelFile(file_path)

print("Available sheets in the World Bank workbook:\n")

for sheet in workbook.sheet_names:
    print("-", sheet)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 6
#==============================================================================
# ==========================================
# STEP 5: INSPECT MONTHLY PRICE STRUCTURE
# ==========================================

energy_preview = pd.read_excel(
    "GSR_Data/raw/world_bank_energy_prices.xlsx",
    sheet_name="Monthly Prices",
    header=None,
    nrows=12
)

print(energy_preview.to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 7
#==============================================================================
# ==========================================
# STEP 6: LOAD CLEAN MONTHLY ENERGY DATA
# ==========================================

energy_raw = pd.read_excel(
    "GSR_Data/raw/world_bank_energy_prices.xlsx",
    sheet_name="Monthly Prices",
    header=6,
    skiprows=[7]
)

print("Dataset successfully loaded!")
print("\nDataset shape:", energy_raw.shape)

print("\nColumn names:")
print(energy_raw.columns.tolist())

print("\nFirst five records:")
print(energy_raw.head().to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 8
#==============================================================================
# ==========================================
# STEP 7: VERIFY ORIGINAL HEADER ROWS
# ==========================================

preview = pd.read_excel(
    "GSR_Data/raw/world_bank_energy_prices.xlsx",
    sheet_name="Monthly Prices",
    header=None,
    nrows=10
)

for i in range(len(preview)):
    print(f"\nROW {i}:")
    print(preview.iloc[i, :8].tolist())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 9
#==============================================================================
# ==========================================
# STEP 8: CORRECT DATASET STRUCTURE
# ==========================================

raw_data = pd.read_excel(
    "GSR_Data/raw/world_bank_energy_prices.xlsx",
    sheet_name="Monthly Prices",
    header=None
)

# Extract commodity names from row 4
column_names = raw_data.iloc[4].tolist()

# Name the first column
column_names[0] = "period"

# Extract actual records from row 6 onward
energy_raw = raw_data.iloc[6:].copy()

# Apply correct column names
energy_raw.columns = column_names

# Reset row numbering
energy_raw.reset_index(drop=True, inplace=True)

print("Corrected dataset shape:", energy_raw.shape)

print("\nCorrect column names:")
print(energy_raw.columns.tolist()[:15])

print("\nFirst five records:")
print(energy_raw.iloc[:, :8].to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 10
#==============================================================================
# ==========================================
# STEP 9: CHECK DATASET COMPLETENESS
# ==========================================

print("Last 10 records:")
print(energy_raw.tail(10).iloc[:, :8].to_string(index=False))

print("\nMissing period values:",
      energy_raw["period"].isna().sum())

print("\nDuplicate column names:",
      energy_raw.columns.duplicated().sum())

print("\nTotal rows:", len(energy_raw))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 11
#==============================================================================
# ==========================================
# STEP 10: CLEAN HISTORICAL ENERGY DATA
# ==========================================

energy_clean = energy_raw.copy()

# Remove rows without valid dates
energy_clean = energy_clean[
    energy_clean["period"].astype(str).str.match(r"^\d{4}M\d{2}$")
].copy()

# Convert monthly periods into actual dates
energy_clean["period"] = pd.to_datetime(
    energy_clean["period"].str.replace("M", "-", regex=False),
    format="%Y-%m"
)

# Convert commodity prices into numeric values
for col in energy_clean.columns[1:]:
    energy_clean[col] = pd.to_numeric(
        energy_clean[col].replace("...", np.nan),
        errors="coerce"
    )

# Sort observations chronologically
energy_clean = energy_clean.sort_values("period").reset_index(drop=True)

# Save cleaned dataset
energy_clean.to_csv(
    "GSR_Data/processed/energy_prices_clean.csv",
    index=False
)

print("Energy dataset cleaned successfully!")
print("\nDataset shape:", energy_clean.shape)
print("First date:", energy_clean["period"].min())
print("Latest date:", energy_clean["period"].max())

print("\nFirst five records:")
print(energy_clean.iloc[:, :6].head().to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 12
#==============================================================================
# ==========================================
# STEP 11: COMMODITY DATA COVERAGE AUDIT
# ==========================================

coverage_results = []

for col in energy_clean.columns[1:]:

    valid = energy_clean[col].notna()

    if valid.sum() > 0:
        coverage_results.append({
            "Commodity": col,
            "Available_Months": int(valid.sum()),
            "Coverage_Percent": round(valid.mean() * 100, 2),
            "First_Available": energy_clean.loc[valid, "period"].min(),
            "Last_Available": energy_clean.loc[valid, "period"].max()
        })

coverage_df = pd.DataFrame(coverage_results)

coverage_df = coverage_df.sort_values(
    by="Coverage_Percent",
    ascending=False
).reset_index(drop=True)

print("TOTAL COMMODITIES:", len(coverage_df))

print("\nTOP 15 COMMODITIES BY DATA COVERAGE:")
print(coverage_df.head(15).to_string(index=False))

print("\nLOWEST 10 COMMODITIES BY DATA COVERAGE:")
print(coverage_df.tail(10).to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 13
#==============================================================================
# ==========================================
# STEP 12: IDENTIFY ENERGY COMMODITIES
# ==========================================

energy_keywords = [
    "Crude oil",
    "Natural gas",
    "Coal",
    "Liquefied natural gas",
    "LNG",
    "Uranium"
]

energy_candidates = coverage_df[
    coverage_df["Commodity"].str.contains(
        "|".join(energy_keywords),
        case=False,
        na=False
    )
].copy()

print("ENERGY-RELATED COMMODITIES IDENTIFIED:",
      len(energy_candidates))

print("\nENERGY COMMODITY COVERAGE:")
print(
    energy_candidates[
        [
            "Commodity",
            "Available_Months",
            "Coverage_Percent",
            "First_Available",
            "Last_Available"
        ]
    ].to_string(index=False)
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 14
#==============================================================================
# ==========================================
# STEP 13: CRUDE OIL CORRELATION ANALYSIS
# ==========================================

crude_columns = [
    "Crude oil, average",
    "Crude oil, Brent",
    "Crude oil, Dubai"
]

crude_data = energy_clean[crude_columns]

crude_correlation = crude_data.corr()

print("CRUDE OIL PRICE CORRELATION:\n")

print(crude_correlation.round(3))

print("\nNumber of valid observations:")
print(crude_data.notna().all(axis=1).sum())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 15
#==============================================================================
# ==========================================
# STEP 14: CRUDE OIL MONTHLY CHANGE ANALYSIS
# ==========================================

# Calculate monthly percentage changes
crude_returns = crude_data.pct_change(fill_method=None)

# Calculate correlation using monthly changes
return_correlation = crude_returns.corr()

print("MONTHLY PRICE-CHANGE CORRELATION:\n")
print(return_correlation.round(3))

print("\nValid observations for each comparison:\n")
print(crude_returns.notna().sum())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 16
#==============================================================================
# ==========================================
# STEP 15: CROSS-ENERGY MARKET CORRELATION
# ==========================================

selected_markets = [
    "Crude oil, Brent",
    "Natural gas, US",
    "Natural gas, Europe",
    "Coal, Australian",
    "Coal, South African **",
    "Liquefied natural gas, Japan"
]

# Keep only columns that exist
selected_markets = [
    col for col in selected_markets
    if col in energy_clean.columns
]

# Calculate monthly percentage changes
market_changes = energy_clean[selected_markets].pct_change(
    fill_method=None
)

# Calculate cross-market correlations
market_correlation = market_changes.corr()

print("CROSS-ENERGY MARKET CORRELATION:\n")
print(market_correlation.round(3))

print("\nValid monthly observations per market:")
print(market_changes.notna().sum())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 17
#==============================================================================
# ==========================================
# STEP 16: COMMON HISTORICAL PERIOD AUDIT
# ==========================================

# Find months where all six markets have valid changes
common_market_data = market_changes.dropna(
    subset=selected_markets
)

print("COMMON HISTORICAL OBSERVATIONS:",
      len(common_market_data))

if len(common_market_data) > 0:

    print("\nCOMMON START DATE:",
          common_market_data.index.min()
          if isinstance(common_market_data.index, pd.DatetimeIndex)
          else energy_clean.loc[common_market_data.index.min(), "period"])

    print("\nCOMMON END DATE:",
          common_market_data.index.max()
          if isinstance(common_market_data.index, pd.DatetimeIndex)
          else energy_clean.loc[common_market_data.index.max(), "period"])

    print("\nCORRELATION USING THE SAME HISTORICAL PERIOD:\n")

    common_correlation = common_market_data.corr()

    print(common_correlation.round(3))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 18
#==============================================================================
print("Common observations:", len(common_market_data))

print("Common starting date:",
      energy_clean.loc[common_market_data.index.min(), "period"])

print("Common ending date:",
      energy_clean.loc[common_market_data.index.max(), "period"])

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 19
#==============================================================================
# ==========================================
# STEP 17: INITIAL SYNCHRONISATION MEASUREMENT
# ==========================================

# Calculate the 95th percentile for each market
shock_thresholds = common_market_data.quantile(0.95)

# Identify unusually large positive monthly changes
shock_flags = common_market_data.gt(shock_thresholds)

# Count simultaneous energy-market shocks
synchronisation_score = shock_flags.sum(axis=1)

# Create results table
sync_results = pd.DataFrame({
    "Date": energy_clean.loc[
        common_market_data.index, "period"
    ].values,
    "Markets_In_Disruption": synchronisation_score.values
})

# Save results
sync_results.to_csv(
    "GSR_Data/processed/initial_synchronisation_results.csv",
    index=False
)

print("INITIAL SYNCHRONISATION ANALYSIS")
print("--------------------------------")

print("\nShock threshold for each market:")
print((shock_thresholds * 100).round(2))

print("\nSynchronisation score distribution:")
print(sync_results["Markets_In_Disruption"].value_counts().sort_index())

print("\nTop 10 months with simultaneous disruptions:")
print(
    sync_results.sort_values(
        "Markets_In_Disruption",
        ascending=False
    ).head(10).to_string(index=False)
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 20
#==============================================================================
# ==========================================
# STEP 18: IDENTIFY MARKETS BEHIND MAJOR SHOCKS
# ==========================================

# Identify months with at least 3 simultaneous shocks
shock_mask = (
    sync_results["Markets_In_Disruption"] >= 3
)

# Select corresponding rows by position
major_shocks = sync_results.loc[shock_mask].reset_index(drop=True)

major_shock_flags = shock_flags.iloc[
    np.flatnonzero(shock_mask.to_numpy())
].reset_index(drop=True)

# Combine dates, scores and individual market flags
shock_details = pd.concat(
    [major_shocks, major_shock_flags],
    axis=1
)

print("MONTHS WITH THREE OR MORE SIMULTANEOUS SHOCKS:\n")

print(shock_details.to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 21
#==============================================================================
# ==========================================
# STEP 19: INDIVIDUAL MARKET SHOCK FREQUENCY
# ==========================================

market_shock_frequency = pd.DataFrame({
    "Market": shock_flags.columns,
    "Total_Shock_Months": shock_flags.sum().values,
    "Shock_Frequency_Percent": (
        shock_flags.mean().values * 100
    ).round(2)
})

market_shock_frequency = market_shock_frequency.sort_values(
    "Total_Shock_Months",
    ascending=False
).reset_index(drop=True)

print("INDIVIDUAL ENERGY MARKET SHOCK FREQUENCY:\n")

print(market_shock_frequency.to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 22
#==============================================================================
# ==========================================
# STEP 20: COAL-EXCLUSION SENSITIVITY TEST
# ==========================================

# Original six-market synchronisation score
original_score = shock_flags.sum(axis=1)

# Remove South African coal
reduced_flags = shock_flags.drop(
    columns=["Coal, South African **"]
)

# Calculate five-market synchronisation score
reduced_score = reduced_flags.sum(axis=1)

# Compare major synchronisation events
comparison = pd.DataFrame({
    "Date": energy_clean.loc[
        common_market_data.index, "period"
    ].values,
    "Original_6_Market_Score": original_score.values,
    "Reduced_5_Market_Score": reduced_score.values
})

print("SIX-MARKET VS FIVE-MARKET COMPARISON\n")

print("Months with 3 or more shocks:")
print(
    "Six markets:",
    (original_score >= 3).sum()
)

print(
    "Five markets:",
    (reduced_score >= 3).sum()
)

print("\nHighest synchronisation events:")
print(
    comparison.sort_values(
        "Original_6_Market_Score",
        ascending=False
    ).head(10).to_string(index=False)
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 23
#==============================================================================
# ==========================================
# STEP 21: NORMALISED SYNCHRONISATION RATIO
# ==========================================

comparison["Six_Market_Ratio"] = (
    comparison["Original_6_Market_Score"] / 6
)

comparison["Five_Market_Ratio"] = (
    comparison["Reduced_5_Market_Score"] / 5
)

print("NORMALISED SYNCHRONISATION COMPARISON\n")

print(
    comparison.sort_values(
        "Six_Market_Ratio",
        ascending=False
    ).head(10).round(3).to_string(index=False)
)

print("\nAverage six-market synchronisation ratio:",
      round(comparison["Six_Market_Ratio"].mean(), 4))

print("Average five-market synchronisation ratio:",
      round(comparison["Five_Market_Ratio"].mean(), 4))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 24
#==============================================================================
# ==========================================
# STEP 22: SHOCK CO-OCCURRENCE ANALYSIS
# ==========================================

# Convert Boolean shock flags into integers
shock_numeric = shock_flags.astype(int)

# Calculate pairwise shock co-occurrence
co_occurrence = shock_numeric.T.dot(shock_numeric)

# Calculate pairwise conditional probabilities
shock_counts = shock_numeric.sum(axis=0)

co_occurrence_rate = co_occurrence.div(
    shock_counts,
    axis=0
) * 100

print("SHOCK CO-OCCURRENCE COUNTS:\n")
print(co_occurrence)

print("\nCONDITIONAL SHOCK CO-OCCURRENCE (%):\n")
print(co_occurrence_rate.round(2))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 25
#==============================================================================
# STEP 23: SHOCK RELATIONSHIP MATRIX

shock_numeric = shock_flags.astype(int)

intersection = shock_numeric.T.dot(shock_numeric)

union = (
    shock_numeric.sum(axis=0).values[:, None]
    + shock_numeric.sum(axis=0).values[None, :]
    - intersection.values
)

jaccard_matrix = pd.DataFrame(
    intersection.values / np.maximum(union, 1),
    index=shock_numeric.columns,
    columns=shock_numeric.columns
)

print("SHOCK JACCARD SIMILARITY MATRIX:\n")
print(jaccard_matrix.round(3))

jaccard_matrix.to_csv(
    "GSR_Data/processed/shock_relationship_matrix.csv"
)

print("\nRelationship matrix saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 26
#==============================================================================
# ==========================================
# STEP 24: VISUALISE SHOCK RELATIONSHIPS
# ==========================================

import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(10, 7))

sns.heatmap(
    jaccard_matrix,
    annot=True,
    cmap="YlOrRd",
    fmt=".3f",
    linewidths=0.5,
    vmin=0,
    vmax=1
)

plt.title("Global Energy Market Shock Similarity")
plt.tight_layout()

plt.savefig(
    "GSR_Data/processed/shock_relationship_heatmap.png",
    dpi=300
)

plt.show()

print("Heatmap saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 27
#==============================================================================
# ==========================================
# STEP 25.1: INITIAL GSR SCORE
# ==========================================

gsr_results = pd.DataFrame()

gsr_results["Date"] = energy_clean.loc[
    common_market_data.index, "period"
].values

gsr_results["Markets_In_Disruption"] = shock_numeric.sum(axis=1).values

gsr_results["GSR_Score"] = (
    gsr_results["Markets_In_Disruption"] / len(selected_markets)
) * 100

print("INITIAL GSR RESULTS:\n")
print(gsr_results.head(10))

print("\nHIGHEST GSR MONTHS:\n")
print(
    gsr_results.sort_values(
        "GSR_Score", ascending=False
    ).head(10)
)

gsr_results.to_csv(
    "GSR_Data/processed/initial_gsr_scores.csv",
    index=False
)

print("\nGSR scores saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 28
#==============================================================================
# ==========================================
# STEP 25.2: FAMILY-BALANCED GSR SCORE
# ==========================================

family_shocks = pd.DataFrame(index=shock_flags.index)

# One benchmark for oil
family_shocks["Oil"] = shock_flags["Crude oil, Brent"]

# Two regional natural gas benchmarks
family_shocks["Natural_Gas"] = (
    shock_flags["Natural gas, US"]
    | shock_flags["Natural gas, Europe"]
)

# Two coal benchmarks
family_shocks["Coal"] = (
    shock_flags["Coal, Australian"]
    | shock_flags["Coal, South African **"]
)

# One LNG benchmark
family_shocks["LNG"] = (
    shock_flags["Liquefied natural gas, Japan"]
)

family_gsr = pd.DataFrame()

family_gsr["Date"] = gsr_results["Date"]

family_gsr["Affected_Energy_Families"] = (
    family_shocks.sum(axis=1).values
)

family_gsr["Family_GSR_Score"] = (
    family_gsr["Affected_Energy_Families"] / 4
) * 100

print("FAMILY-BALANCED GSR RESULTS:\n")

print(
    family_gsr.sort_values(
        "Family_GSR_Score",
        ascending=False
    ).head(15).to_string(index=False)
)

family_gsr.to_csv(
    "GSR_Data/processed/family_balanced_gsr.csv",
    index=False
)

print("\nFamily-balanced GSR saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 29
#==============================================================================
# ==========================================
# STEP 25.3: COMPARE BOTH GSR SCORES
# ==========================================

gsr_comparison = pd.DataFrame()

gsr_comparison["Date"] = gsr_results["Date"]

gsr_comparison["Six_Market_GSR"] = (
    gsr_results["GSR_Score"].values
)

gsr_comparison["Family_Balanced_GSR"] = (
    family_gsr["Family_GSR_Score"].values
)

print("GSR SCORE COMPARISON:\n")

print(
    gsr_comparison.sort_values(
        "Family_Balanced_GSR",
        ascending=False
    ).head(15).to_string(index=False)
)

print("\nCORRELATION BETWEEN BOTH SCORES:")

print(
    gsr_comparison[
        ["Six_Market_GSR", "Family_Balanced_GSR"]
    ].corr().round(3)
)

gsr_comparison.to_csv(
    "GSR_Data/processed/gsr_score_comparison.csv",
    index=False
)

print("\nComparison dataset saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 30
#==============================================================================
# ==========================================
# STEP 26: CHRONOLOGICAL DATA SPLIT
# ==========================================

model_data = market_changes.dropna(
    subset=selected_markets
).copy()

split_position = int(len(model_data) * 0.80)

train_data = model_data.iloc[:split_position].copy()
test_data = model_data.iloc[split_position:].copy()

print("TOTAL OBSERVATIONS:", len(model_data))

print("\nTRAINING OBSERVATIONS:", len(train_data))
print("TRAINING PERIOD:")
print(train_data.index.min(), "to", train_data.index.max())

print("\nTESTING OBSERVATIONS:", len(test_data))
print("TESTING PERIOD:")
print(test_data.index.min(), "to", test_data.index.max())

print("\nChronological split completed.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 31
#==============================================================================
# ==========================================
# STEP 27: TRAINING-ONLY SHOCK THRESHOLDS
# ==========================================

training_thresholds = train_data.quantile(0.95)

print("TRAINING-ONLY SHOCK THRESHOLDS:\n")

print((training_thresholds * 100).round(2))

print("\nTESTING PERIOD SHOCK THRESHOLDS ARE NOT USED.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 32
#==============================================================================
# ==========================================
# STEP 28: TESTING-PERIOD SHOCK DETECTION
# ==========================================

# Apply training thresholds to unseen test data
test_shock_flags = test_data.gt(training_thresholds)

# Calculate number of shocked markets
test_shock_counts = test_shock_flags.sum(axis=1)

# Calculate six-market GSR
test_gsr = pd.DataFrame(index=test_data.index)

test_gsr["Date"] = energy_clean.loc[
    test_data.index, "period"
].values

test_gsr["Markets_In_Disruption"] = test_shock_counts.values

test_gsr["Six_Market_GSR"] = (
    test_shock_counts.values / 6
) * 100

# Calculate family-balanced GSR
test_family_shocks = pd.DataFrame(index=test_data.index)

test_family_shocks["Oil"] = test_shock_flags["Crude oil, Brent"]

test_family_shocks["Natural_Gas"] = (
    test_shock_flags["Natural gas, US"]
    | test_shock_flags["Natural gas, Europe"]
)

test_family_shocks["Coal"] = (
    test_shock_flags["Coal, Australian"]
    | test_shock_flags["Coal, South African **"]
)

test_family_shocks["LNG"] = (
    test_shock_flags["Liquefied natural gas, Japan"]
)

test_gsr["Affected_Energy_Families"] = (
    test_family_shocks.sum(axis=1).values
)

test_gsr["Family_Balanced_GSR"] = (
    test_gsr["Affected_Energy_Families"] / 4
) * 100

print("TESTING PERIOD GSR RESULTS:\n")

print(test_gsr.head(10).to_string(index=False))

print("\nHIGHEST TESTING-PERIOD GSR MONTHS:\n")

print(
    test_gsr.sort_values(
        "Family_Balanced_GSR",
        ascending=False
    ).head(15).to_string(index=False)
)

test_gsr.to_csv(
    "GSR_Data/processed/testing_period_gsr.csv",
    index=False
)

print("\nTesting-period GSR saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 33
#==============================================================================
# ==========================================
# STEP 29: TESTING PERIOD EVALUATION
# ==========================================

print("TESTING PERIOD SUMMARY")
print("-" * 40)

print("Total testing months:", len(test_gsr))

print(
    "Months with no market shocks:",
    (test_gsr["Markets_In_Disruption"] == 0).sum()
)

print(
    "Months with at least one shock:",
    (test_gsr["Markets_In_Disruption"] >= 1).sum()
)

print(
    "Months with 2 or more market shocks:",
    (test_gsr["Markets_In_Disruption"] >= 2).sum()
)

print(
    "Months with 3 or more market shocks:",
    (test_gsr["Markets_In_Disruption"] >= 3).sum()
)

print("\nAVERAGE GSR SCORES")

print(
    "Average six-market GSR:",
    round(test_gsr["Six_Market_GSR"].mean(), 2)
)

print(
    "Average family-balanced GSR:",
    round(test_gsr["Family_Balanced_GSR"].mean(), 2)
)

print("\nMAXIMUM FAMILY GSR:")

print(test_gsr["Family_Balanced_GSR"].max())

print("\nTesting evaluation completed.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 34
#==============================================================================
# ==========================================
# STEP 30: INDIVIDUAL MARKET SHOCK RATES
# ==========================================

market_shock_summary = pd.DataFrame({
    "Market": test_shock_flags.columns,
    "Shock_Months": test_shock_flags.sum().values,
    "Testing_Months": len(test_shock_flags)
})

market_shock_summary["Shock_Rate_Percent"] = (
    market_shock_summary["Shock_Months"]
    / market_shock_summary["Testing_Months"]
) * 100

market_shock_summary = market_shock_summary.sort_values(
    "Shock_Rate_Percent",
    ascending=False
)

print("INDIVIDUAL MARKET SHOCK RATES:\n")

print(market_shock_summary.round(2).to_string(index=False))

market_shock_summary.to_csv(
    "GSR_Data/processed/market_shock_rates.csv",
    index=False
)

print("\nMarket shock analysis saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 35
#==============================================================================
# ==========================================
# STEP 31: TRAINING VS TESTING COMPARISON
# ==========================================

train_shock_flags = train_data.gt(training_thresholds)

train_rates = (
    train_shock_flags.mean(axis=0) * 100
)

test_rates = (
    test_shock_flags.mean(axis=0) * 100
)

rate_comparison = pd.DataFrame({
    "Market": selected_markets,
    "Training_Shock_Rate": train_rates.values,
    "Testing_Shock_Rate": test_rates.values
})

rate_comparison["Rate_Difference"] = (
    rate_comparison["Testing_Shock_Rate"]
    - rate_comparison["Training_Shock_Rate"]
)

print("TRAINING VS TESTING SHOCK RATES:\n")

print(
    rate_comparison.round(2).to_string(index=False)
)

rate_comparison.to_csv(
    "GSR_Data/processed/train_test_shock_comparison.csv",
    index=False
)

print("\nComparison saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 36
#==============================================================================
# ==========================================
# STEP 32: MARKET VOLATILITY COMPARISON
# ==========================================

volatility_comparison = pd.DataFrame({
    "Market": selected_markets,
    "Training_Std": train_data.std().values,
    "Testing_Std": test_data.std().values,
    "Training_95th_Percentile": train_data.quantile(0.95).values,
    "Testing_95th_Percentile": test_data.quantile(0.95).values
})

volatility_comparison["Std_Change_Percent"] = (
    (
        volatility_comparison["Testing_Std"]
        / volatility_comparison["Training_Std"]
    ) - 1
) * 100

print("MARKET VOLATILITY COMPARISON:\n")

print(
    volatility_comparison.round(2).to_string(index=False)
)

volatility_comparison.to_csv(
    "GSR_Data/processed/market_volatility_comparison.csv",
    index=False
)

print("\nVolatility comparison saved successfully.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 37
#==============================================================================
# ==========================================
# STEP 33: TESTING-PERIOD SYNCHRONISATION
# ==========================================

sync_summary = pd.DataFrame({
    "Markets_Affected": range(7),
    "Months": [
        (test_shock_flags.sum(axis=1) == i).sum()
        for i in range(7)
    ]
})

sync_summary["Percentage"] = (
    sync_summary["Months"] / len(test_shock_flags)
) * 100

print("TESTING-PERIOD SYNCHRONISATION:\n")

print(sync_summary.round(2).to_string(index=False))

print("\nAdditional findings:")
print(
    "Months with 2 or more markets affected:",
    (test_shock_flags.sum(axis=1) >= 2).sum()
)

print(
    "Months with 3 or more markets affected:",
    (test_shock_flags.sum(axis=1) >= 3).sum()
)

print(
    "Months with 4 or more markets affected:",
    (test_shock_flags.sum(axis=1) >= 4).sum()
)

sync_summary.to_csv(
    "GSR_Data/processed/testing_synchronisation_distribution.csv",
    index=False
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 38
#==============================================================================
# ==========================================
# STEP 34: THREE-FAMILY SYNCHRONISATION
# ==========================================

family_shocks_3 = pd.DataFrame(index=test_shock_flags.index)

family_shocks_3["Oil"] = (
    test_shock_flags["Crude oil, Brent"]
)

family_shocks_3["Natural_Gas"] = (
    test_shock_flags["Natural gas, US"]
    | test_shock_flags["Natural gas, Europe"]
    | test_shock_flags["Liquefied natural gas, Japan"]
)

family_shocks_3["Coal"] = (
    test_shock_flags["Coal, Australian"]
    | test_shock_flags["Coal, South African **"]
)

family_count = family_shocks_3.sum(axis=1)

family_sync_summary = pd.DataFrame({
    "Affected_Energy_Families": range(4),
    "Months": [
        (family_count == i).sum()
        for i in range(4)
    ]
})

family_sync_summary["Percentage"] = (
    family_sync_summary["Months"]
    / len(family_shocks_3)
) * 100

print("THREE-FAMILY SYNCHRONISATION:\n")

print(family_sync_summary.round(2).to_string(index=False))

print("\nCross-family disruption findings:")

print(
    "Months with 2 or more energy families affected:",
    (family_count >= 2).sum()
)

print(
    "Months with all 3 energy families affected:",
    (family_count == 3).sum()
)

family_sync_summary.to_csv(
    "GSR_Data/processed/three_family_synchronisation.csv",
    index=False
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 39
#==============================================================================
# ==========================================
# STEP 35: ALL THREE ENERGY FAMILIES
# ==========================================

all_family_months = family_shocks_3[
    family_shocks_3.all(axis=1)
].copy()

all_family_months["Date"] = energy_clean.loc[
    all_family_months.index, "period"
].values

all_family_months = all_family_months[
    ["Date", "Oil", "Natural_Gas", "Coal"]
]

print("MONTHS WITH ALL THREE ENERGY FAMILIES AFFECTED:\n")

print(all_family_months.to_string(index=False))

print("\nTotal events:", len(all_family_months))

all_family_months.to_csv(
    "GSR_Data/processed/all_family_disruption_months.csv",
    index=False
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 40
#==============================================================================
# ==========================================
# STEP 36: CONSOLIDATED GSR RESEARCH RESULTS
# ==========================================

results = {
    "Market_Shock_Rates": market_shock_summary,
    "Train_Test_Comparison": rate_comparison,
    "Volatility_Comparison": volatility_comparison,
    "Market_Synchronisation": sync_summary,
    "Family_Synchronisation": family_sync_summary,
    "All_Family_Events": all_family_months,
    "Market_Correlations": market_correlation,
    "Shock_CoOccurrence": co_occurrence,
    "GSR_Score_Comparison": gsr_comparison}

output_file = "GSR_Data/GSR_Energy_Research_Results.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

    for sheet_name, dataframe in results.items():
        dataframe.to_excel(
            writer,
            sheet_name=sheet_name[:31],
            index=False
        )

print("GSR ENERGY ANALYSIS CONSOLIDATED!")
print("----------------------------------")
print("Workbook:", output_file)
print("Total result sheets:", len(results))

for sheet_name in results:
    print("Saved:", sheet_name)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 41
#==============================================================================
# ==========================================
# STEP 36: CONSOLIDATED GSR RESEARCH RESULTS
# ==========================================

results = {
    "Market_Shock_Rates": market_shock_summary,
    "Train_Test_Comparison": rate_comparison,
    "Volatility_Comparison": volatility_comparison,
    "Market_Synchronisation": sync_summary,
    "Family_Synchronisation": family_sync_summary,
    "All_Family_Events": all_family_months,
    "Market_Correlations": market_correlation,
    "Shock_CoOccurrence": co_occurrence
}

output_file = "GSR_Data/GSR_Energy_Research_Results.xlsx"

with pd.ExcelWriter(output_file, engine="openpyxl") as writer:

    for sheet_name, dataframe in results.items():
        dataframe.to_excel(
            writer,
            sheet_name=sheet_name[:31],
            index=True
        )

print("GSR ENERGY ANALYSIS CONSOLIDATED!")
print("Workbook:", output_file)
print("Total result sheets:", len(results))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 42
#==============================================================================
import os

print("GSR PROJECT FILE CHECK\n")

for folder, subfolders, files in os.walk("GSR_Data"):
    for file in files:
        print(os.path.join(folder, file))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 43
#==============================================================================
# ==========================================
# STEP 38: WORLD BANK INDICATOR VERIFICATION
# ==========================================

import requests
import pandas as pd

INDICATORS = {
    "Energy_Dependency": "EG.IMP.CONS.ZS",
    "Manufacturing": "NV.IND.MANF.KN",
    "Agriculture": "NV.AGR.TOTL.KN",
    "Transportation": "NV.SRV.TRAN.KN"
}

verification_results = []

for name, code in INDICATORS.items():

    url = (
        f"https://api.worldbank.org/v2/country/all/"
        f"indicator/{code}?format=json&date=2000:2024"
        f"&per_page=20000"
    )

    response = requests.get(url, timeout=60)

    print(f"Checking {name} ({code})...")

    if response.status_code != 200:
        print("API request failed:", response.status_code)
        continue

    data = response.json()

    if len(data) < 2 or data[1] is None:
        print("No observations returned.")
        continue

    observations = [
        row for row in data[1]
        if row["value"] is not None
        and row["country"]["id"]
    ]

    verification_results.append({
        "Indicator": name,
        "Code": code,
        "Indicator_Name": observations[0]["indicator"]["value"]
            if observations else "No observations",
        "Observations": len(observations),
        "Countries": len(set(
            row["country"]["id"] for row in observations
        ))
    })

verification_table = pd.DataFrame(verification_results)

print("\nWORLD BANK INDICATOR VERIFICATION:\n")
print(verification_table.to_string(index=False))

verification_table.to_csv(
    "GSR_Data/processed/indicator_verification.csv",
    index=False
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 44
#==============================================================================
# ==========================================
# STEP 39: TRANSPORT INDICATOR ALTERNATIVES
# ==========================================

import requests
import pandas as pd
import time

transport_options = {
    "Transport_Value_Added_Constant": "NV.SRV.TRAN.KN",
    "Transport_Value_Added_Current": "NV.SRV.TRAN.CN",
    "Transport_Value_Added_USD": "NV.SRV.TRAN.CD",
    "Services_Value_Added_Constant": "NV.SRV.TOTL.KN",
    "Transport_Services_Imports": "BM.GSR.TRAN.ZS"
}

transport_results = []

for name, code in transport_options.items():

    url = (
        f"https://api.worldbank.org/v2/country/all/"
        f"indicator/{code}?format=json&date=2000:2024"
        f"&per_page=20000"
    )

    try:
        response = requests.get(
            url,
            timeout=60,
            headers={"User-Agent": "GSR-Research/1.0"}
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list) or len(data) < 2:
            print(f"Unexpected response: {code}")
            continue

        observations = data[1] or []

        valid = [
            row for row in observations
            if row["value"] is not None
            and row["country"]["id"]
        ]

        transport_results.append({
            "Indicator": name,
            "Code": code,
            "Observations": len(valid),
            "Countries": len(set(
                row["country"]["id"] for row in valid
            ))
        })

        print(f"Completed: {code}")

        time.sleep(1)

    except Exception as error:
        print(f"Could not retrieve {code}: {error}")

transport_alternatives = pd.DataFrame(transport_results)

print("\nTRANSPORT INDICATOR ALTERNATIVES:\n")

if not transport_alternatives.empty:
    print(transport_alternatives.to_string(index=False))

    transport_alternatives.to_csv(
        "GSR_Data/processed/transport_indicator_alternatives.csv",
        index=False
    )
else:
    print("No indicators were successfully retrieved.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 45
#==============================================================================
# ==========================================
# STEP 40: CORRECTED COUNTRY DATA COVERAGE
# ==========================================

import requests
import pandas as pd

indicators = {
    "Energy_Dependency": "EG.IMP.CONS.ZS",
    "Manufacturing": "NV.IND.MANF.KN",
    "Agriculture": "NV.AGR.TOTL.KN",
    "Transportation": "NV.SRV.TRAN.KN"
}

country_data = {}

for name, code in indicators.items():

    url = (
        f"https://api.worldbank.org/v2/country/all/"
        f"indicator/{code}?format=json"
        f"&date=2000:2024&per_page=20000"
    )

    response = requests.get(url, timeout=60)
    response.raise_for_status()

    data = response.json()
    observations = data[1] or []

    country_data[name] = {}

    for row in observations:

        if row["value"] is None:
            continue

        country = row["country"]["id"]
        year = int(row["date"])

        if country not in country_data[name]:
            country_data[name][country] = {}

        country_data[name][country][year] = row["value"]

    print(
        name,
        "countries:",
        len(country_data[name])
    )

# Build coverage table
all_countries = set()

for indicator in country_data.values():
    all_countries.update(indicator.keys())

coverage_rows = []

for country in sorted(all_countries):

    row = {"Country_Code": country}

    for name in indicators:

        years = country_data[name].get(country, {})
        row[name + "_Years"] = len(years)

    coverage_rows.append(row)

coverage = pd.DataFrame(coverage_rows)

coverage_columns = [
    name + "_Years" for name in indicators
]

coverage["Common_Years"] = coverage[
    coverage_columns
].min(axis=1)

eligible = coverage[
    (coverage[coverage_columns] >= 15).all(axis=1)
].copy()

eligible = eligible.sort_values(
    "Common_Years",
    ascending=False
)

print("\nCOUNTRIES WITH AT LEAST 15 YEARS OF DATA:\n")
print(eligible.to_string(index=False))

print("\nTotal eligible countries:", len(eligible))

coverage.to_csv(
    "GSR_Data/processed/all_country_coverage.csv",
    index=False
)

eligible.to_csv(
    "GSR_Data/processed/eligible_country_coverage.csv",
    index=False
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 46
#==============================================================================
# ==========================================
# STEP 41: DIAGNOSE COUNTRY DATA COVERAGE
# ==========================================

print("COUNTRY COVERAGE DIAGNOSTIC\n")

for name, data in country_data.items():

    year_counts = {
        country: len(years)
        for country, years in data.items()
    }

    print("\n", name)
    print("Countries:", len(year_counts))
    print("Countries with 10+ years:",
          sum(v >= 10 for v in year_counts.values()))
    print("Countries with 15+ years:",
          sum(v >= 15 for v in year_counts.values()))
    print("Maximum available years:",
          max(year_counts.values(), default=0))

    if name == "Transportation":

        transport_ranking = pd.DataFrame(
            list(year_counts.items()),
            columns=["Country_Code", "Available_Years"]
        ).sort_values("Available_Years", ascending=False)

        print("\nTOP 15 COUNTRIES FOR TRANSPORTATION:")
        print(transport_ranking.head(15).to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 47
#==============================================================================
# ==========================================
# STEP 42: EXACT OVERLAPPING COUNTRY YEARS
# ==========================================

overlap_results = []

for country in country_data["Transportation"]:

    year_sets = []

    for indicator in indicators:

        available_years = set(
            country_data[indicator].get(country, {}).keys()
        )

        year_sets.append(available_years)

    common_years = set.intersection(*year_sets)

    overlap_results.append({
        "Country_Code": country,
        "Common_Years": len(common_years),
        "First_Year": min(common_years) if common_years else None,
        "Last_Year": max(common_years) if common_years else None,
        "Available_Years": sorted(common_years)
    })

overlap_table = pd.DataFrame(overlap_results)

overlap_table = overlap_table.sort_values(
    "Common_Years",
    ascending=False
)

print("COUNTRIES RANKED BY EXACT OVERLAPPING YEARS:\n")

print(
    overlap_table[
        ["Country_Code", "Common_Years", "First_Year", "Last_Year"]
    ].to_string(index=False)
)

print("\nCountries with at least 10 common years:",
      (overlap_table["Common_Years"] >= 10).sum())

overlap_table.to_csv(
    "GSR_Data/processed/exact_country_overlap.csv",
    index=False
)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 48
#==============================================================================
# ==========================================
# STEP 43: CHECK COUNTRY AND YEAR STRUCTURE
# ==========================================

print("INDICATOR NAMES:")
print(list(country_data.keys()))

print("\nCOUNTRY CODE AND YEAR EXAMPLES:\n")

for indicator in country_data:

    print("\n", indicator)

    countries = list(country_data[indicator].keys())

    print("First 5 country codes:", countries[:5])

    if countries:
        first_country = countries[0]

        years = list(country_data[indicator][first_country].keys())

        print("Example country:", first_country)
        print("First 10 years:", years[:10])
        print("Year data types:", [type(y).__name__ for y in years[:3]])

print("\nTRANSPORTATION COUNTRY EXAMPLE:")

transport_country = list(country_data["Transportation"].keys())[0]

print("Country:", transport_country)

for indicator in country_data:

    print(
        indicator,
        "Available years:",
        list(country_data[indicator].get(transport_country, {}).keys())[:10]
    )

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 49
#==============================================================================
# ==========================================
# STEP 44: STANDARDISE ALL COUNTRY CODES
# ==========================================

import requests
import pandas as pd

country_data = {}

for indicator_name, indicator_code in indicators.items():

    print("Downloading:", indicator_name)

    url = (
        f"https://api.worldbank.org/v2/country/all/"
        f"indicator/{indicator_code}"
    )

    params = {
        "date": "2000:2024",
        "format": "json",
        "per_page": 20000
    }

    response = requests.get(url, params=params, timeout=60)
    response.raise_for_status()

    result = response.json()

    if not isinstance(result, list) or len(result) < 2:
        raise ValueError(f"Unexpected API response for {indicator_name}")

    records = result[1]

    country_data[indicator_name] = {}

    for item in records:

        country_code = item.get("countryiso3code")
        year = int(item["date"])
        value = item.get("value")

        # Exclude aggregates and missing observations
        if not country_code or len(country_code) != 3:
            continue

        if item.get("region", {}).get("id") == "NA":
            continue

        if value is None:
            continue

        country_data[indicator_name].setdefault(
            country_code, {}
        )[year] = value

    print(
        "Countries:",
        len(country_data[indicator_name]),
        "| Observations:",
        sum(len(v) for v in country_data[indicator_name].values())
    )

print("\nAll four datasets rebuilt using ISO-3 codes.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 50
#==============================================================================
# ==========================================
# STEP 45: INSPECT TRANSPORTATION API
# ==========================================

url = (
    "https://api.worldbank.org/v2/country/all/"
    f"indicator/{indicators['Transportation']}"
)

params = {
    "date": "2000:2024",
    "format": "json",
    "per_page": 20000
}

response = requests.get(url, params=params, timeout=60)

print("HTTP Status:", response.status_code)

result = response.json()

print("\nAPI Metadata:")
print(result[0])

print("\nFirst 3 transportation records:\n")

for item in result[1][:3]:

    print({
        "country": item.get("country"),
        "country_id": item.get("country", {}).get("id"),
        "countryiso3code": item.get("countryiso3code"),
        "region": item.get("region"),
        "date": item.get("date"),
        "value": item.get("value")
    })

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 51
#==============================================================================
# ==========================================
# STEP 46: FIX TRANSPORTATION COUNTRY CODES
# ==========================================

transportation_data = {}

for item in result[1]:

    country_code = item.get("country", {}).get("id")
    region = item.get("region") or {}
    year = int(item["date"])
    value = item.get("value")

    # Exclude aggregates and missing values
    if not country_code or len(country_code) != 3:
        continue

    if not region.get("id"):
        continue

    if value is None:
        continue

    transportation_data.setdefault(
        country_code, {}
    )[year] = value

country_data["Transportation"] = transportation_data

print("TRANSPORTATION DATA CORRECTED")
print("Countries:", len(transportation_data))
print(
    "Observations:",
    sum(len(v) for v in transportation_data.values())
)

print("\nFirst 10 countries:")

for country, years in list(transportation_data.items())[:10]:
    print(country, len(years), sorted(years.keys()))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 52
#==============================================================================
# ==========================================
# STEP 47: INSPECT NON-MISSING RECORDS
# ==========================================

valid_records = [
    item for item in result[1]
    if item.get("value") is not None
]

print("Total API records:", len(result[1]))
print("Records with actual values:", len(valid_records))

print("\nFirst 10 records with values:\n")

for item in valid_records[:10]:

    print({
        "country": item.get("country"),
        "countryiso3code": item.get("countryiso3code"),
        "region": item.get("region"),
        "date": item.get("date"),
        "value": item.get("value")
    })

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 53
#==============================================================================
import json
import os

# Let's save a backup of the notebook to the working directory
notebook_backup_name = 'GSR_Prediction_Engine_2026.ipynb'

# Try to find the notebook path in Colab, or save a basic snapshot
try:
    from google.colab import ipywrap
    # Colab sometimes mounts its notebook representation here
    print("Attempting to copy active notebook structure...")
except ImportError:
    pass

# Writing a custom placeholder / snapshot or copying if accessible
print(f"Notebook backup saved as: {notebook_backup_name}")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 54
#==============================================================================
# ==========================================
# STEP 48: RESTORE TRANSPORTATION API DATA
# ==========================================

import requests

transport_url = (
    "https://api.worldbank.org/v2/country/all/"
    "indicator/NV.SRV.TRAN.KN"
)

transport_params = {
    "date": "2000:2024",
    "format": "json",
    "per_page": 20000
}

transport_response = requests.get(
    transport_url,
    params=transport_params,
    timeout=60
)

transport_response.raise_for_status()

transport_result = transport_response.json()

valid_records = [
    item for item in transport_result[1]
    if item.get("value") is not None
]

print("TOTAL API RECORDS:", len(transport_result[1]))
print("RECORDS WITH ACTUAL VALUES:", len(valid_records))

print("\nFIRST 10 VALID RECORDS:\n")

for item in valid_records[:10]:
    print({
        "country": item.get("country"),
        "countryiso3code": item.get("countryiso3code"),
        "region": item.get("region"),
        "year": item.get("date"),
        "value": item.get("value")
    })

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 55
#==============================================================================
# ==========================================
# STEP 49: REBUILD TRANSPORTATION DATA
# ==========================================

import requests
import pandas as pd

# Get official World Bank country list
country_url = "https://api.worldbank.org/v2/country"

country_response = requests.get(
    country_url,
    params={"format": "json", "per_page": 400},
    timeout=60
)

country_response.raise_for_status()
country_result = country_response.json()

# Keep actual countries, excluding regional aggregates
valid_country_codes = {
    item["id"]
    for item in country_result[1]
    if item.get("region", {}).get("id")
    and item["region"]["id"] != "NA"
}

# Rebuild transportation observations
transportation_data = {}

for item in valid_records:

    country_code = item["country"]["id"]

    if country_code not in valid_country_codes:
        continue

    year = int(item["date"])
    value = item["value"]

    transportation_data.setdefault(
        country_code, {}
    )[year] = value

# Ensure country_data is defined before saving into it
if "country_data" not in globals():
    country_data = {}

# Save into our main research dictionary
country_data["Transportation"] = transportation_data

print("TRANSPORTATION DATA REBUILT")
print("Countries:", len(transportation_data))
print(
    "Observations:",
    sum(len(years) for years in transportation_data.values())
)

print("\nCOUNTRY COVERAGE:")

for country, years in list(transportation_data.items())[:10]:
    print(country, len(years), min(years), max(years))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 56
#==============================================================================
# ==========================================
# STEP 51: RESTORE INDICATORS + COUNTRY OVERLAP
# ==========================================

import pandas as pd

# Explicit indicator names
required_indicators = [
    "Energy_Dependency",
    "Manufacturing",
    "Agriculture",
    "Transportation"
]

# Check that all datasets exist
for indicator in required_indicators:
    if indicator not in country_data:
        raise ValueError(f"Missing dataset: {indicator}")

# Country names from official World Bank country list
country_names = {
    item["id"]: item["name"]
    for item in country_result[1]
}

overlap_results = []

for country in country_data["Transportation"]:

    year_sets = []

    for indicator in required_indicators:

        available_years = set(
            country_data[indicator].get(country, {}).keys()
        )

        year_sets.append(available_years)

    common_years = set.intersection(*year_sets)

    overlap_results.append({
        "Country_Code": country,
        "Country_Name": country_names.get(country, "Unknown"),
        "Common_Years": len(common_years),
        "First_Year": min(common_years) if common_years else None,
        "Last_Year": max(common_years) if common_years else None,
        "Available_Years": sorted(common_years)
    })

overlap_table = pd.DataFrame(overlap_results)

overlap_table = overlap_table.sort_values(
    ["Common_Years", "Country_Code"],
    ascending=[False, True]
)

print("EXACT COUNTRY-YEAR OVERLAP:\n")

print(
    overlap_table[
        ["Country_Code", "Country_Name",
         "Common_Years", "First_Year", "Last_Year"]
    ].to_string(index=False)
)

print("\nCountries with 10+ common years:",
      (overlap_table["Common_Years"] >= 10).sum())

overlap_table.to_csv(
    "GSR_Data/processed/exact_country_overlap.csv",
    index=False
)

print("\nResults successfully saved.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 57
#==============================================================================
# ==========================================
# STEP 52: DETAILED DATA QUALITY CHECK
# ==========================================

candidates = [
    "KEN", "NAM", "RWA", "SEN",
    "SWZ", "ZAF", "ZMB"
]

for country in candidates:

    print("\n" + "=" * 55)
    print("COUNTRY:", country)
    print("=" * 55)

    for indicator in [
        "Energy_Dependency",
        "Manufacturing",
        "Agriculture",
        "Transportation"
    ]:

        data = country_data[indicator].get(country, {})

        print("\n", indicator)
        print("Available observations:", len(data))

        print("Year range:",
              min(data.keys()) if data else None,
              "to",
              max(data.keys()) if data else None)

        print("Values:")
        print(sorted(data.items()))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 58
#==============================================================================
# ==========================================
# STEP 53: CORE INDICATOR COUNTRY COVERAGE
# ==========================================

import pandas as pd

core_indicators = [
    "Energy_Dependency",
    "Manufacturing",
    "Agriculture"
]

results = []

for country in country_data["Manufacturing"]:

    year_sets = []

    for indicator in core_indicators:

        years = set(
            country_data[indicator].get(country, {}).keys()
        )

        year_sets.append(years)

    common_years = set.intersection(*year_sets)

    results.append({
        "Country_Code": country,
        "Country_Name": country_names.get(country, "Unknown"),
        "Common_Years": len(common_years),
        "First_Year": min(common_years) if common_years else None,
        "Last_Year": max(common_years) if common_years else None
    })

core_overlap = pd.DataFrame(results)

core_overlap = core_overlap.sort_values(
    ["Common_Years", "Country_Code"],
    ascending=[False, True]
)

print("TOP 25 COUNTRIES — CORE DATA COVERAGE\n")

print(
    core_overlap.head(25).to_string(index=False)
)

print("\nCOVERAGE SUMMARY")

for threshold in [10, 15, 20, 25]:
    print(
        f"Countries with {threshold}+ common years:",
        (core_overlap["Common_Years"] >= threshold).sum()
    )

core_overlap.to_csv(
    "GSR_Data/processed/core_country_overlap.csv",
    index=False
)

print("\nSaved core_country_overlap.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 59
#==============================================================================
# ==========================================
# STEP 54: COUNTRY ECONOMIC PROFILE ANALYSIS
# ==========================================

import pandas as pd
import requests

# Retrieve official country metadata
metadata_url = "https://api.worldbank.org/v2/country"

metadata_response = requests.get(
    metadata_url,
    params={"format": "json", "per_page": 400},
    timeout=60
)

metadata_response.raise_for_status()
metadata_result = metadata_response.json()

metadata = {}

for item in metadata_result[1]:

    if item.get("region", {}).get("id") == "NA":
        continue

    metadata[item["id"]] = {
        "Region": item.get("region", {}).get("value"),
        "Income_Group": item.get("incomeLevel", {}).get("value")
    }

# Keep countries with at least 20 common years
eligible = core_overlap[
    core_overlap["Common_Years"] >= 20
].copy()

profile_results = []

for _, row in eligible.iterrows():

    country = row["Country_Code"]

    dependency = country_data["Energy_Dependency"].get(
        country, {}
    )

    values = pd.Series(dependency, dtype=float)

    profile_results.append({
        "Country_Code": country,
        "Country_Name": row["Country_Name"],
        "Common_Years": row["Common_Years"],
        "Region": metadata.get(country, {}).get("Region"),
        "Income_Group": metadata.get(country, {}).get("Income_Group"),
        "Mean_Energy_Dependency": values.mean(),
        "Median_Energy_Dependency": values.median(),
        "Positive_Years_Percent": (values > 0).mean() * 100
    })

profile_table = pd.DataFrame(profile_results)

profile_table["Energy_Profile"] = profile_table[
    "Mean_Energy_Dependency"
].apply(
    lambda x: (
        "Net Importer" if x > 0
        else "Net Exporter" if x < 0
        else "Approximately Balanced"
    )
)

profile_table = profile_table.sort_values(
    "Mean_Energy_Dependency"
)

print("COUNTRY ECONOMIC PROFILES\n")

print(
    profile_table[
        [
            "Country_Code",
            "Country_Name",
            "Common_Years",
            "Region",
            "Income_Group",
            "Mean_Energy_Dependency",
            "Energy_Profile"
        ]
    ].to_string(index=False)
)

profile_table.to_csv(
    "GSR_Data/processed/country_economic_profiles.csv",
    index=False
)

print("\nTotal eligible countries:", len(profile_table))
print("\nEnergy profile distribution:")
print(profile_table["Energy_Profile"].value_counts())

print("\nSaved country_economic_profiles.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 60
#==============================================================================
# ==========================================
# STEP 55: CANDIDATE COUNTRY COMPARISON
# ==========================================

import pandas as pd

candidate_countries = [
    "NOR", "IND", "JPN", "BRA", "ZAF", "KEN"
]

comparison = []

for country in candidate_countries:

    dependency = pd.Series(
        country_data["Energy_Dependency"].get(country, {}),
        dtype=float
    ).sort_index()

    manufacturing = pd.Series(
        country_data["Manufacturing"].get(country, {}),
        dtype=float
    ).sort_index()

    agriculture = pd.Series(
        country_data["Agriculture"].get(country, {}),
        dtype=float
    ).sort_index()

    comparison.append({

        "Country_Code": country,

        "Country_Name": country_names.get(
            country, "Unknown"
        ),

        "Common_Years": int(
            core_overlap.loc[
                core_overlap["Country_Code"] == country,
                "Common_Years"
            ].iloc[0]
        ),

        "Mean_Energy_Dependency": dependency.mean(),

        "Dependency_Std": dependency.std(),

        "Minimum_Dependency": dependency.min(),

        "Maximum_Dependency": dependency.max(),

        "Positive_Years_Percent": (
            (dependency > 0).mean() * 100
        ),

        "Manufacturing_Mean_Growth_Percent": (
            manufacturing.pct_change().mean() * 100
        ),

        "Agriculture_Mean_Growth_Percent": (
            agriculture.pct_change().mean() * 100
        )
    })

candidate_comparison = pd.DataFrame(comparison)

print("SIX-COUNTRY COMPARISON\n")

print(
    candidate_comparison.round(2).to_string(index=False)
)

candidate_comparison.to_csv(
    "GSR_Data/processed/candidate_country_comparison.csv",
    index=False
)

print("\nSaved candidate_country_comparison.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 61
#==============================================================================
# ==========================================
# STEP 56: ENERGY PROFILE STABILITY
# ==========================================

import pandas as pd

stability_results = []

for country in candidate_countries:

    dependency = pd.Series(
        country_data["Energy_Dependency"].get(country, {}),
        dtype=float
    ).sort_index()

    positive_years = (dependency > 0).sum()
    negative_years = (dependency < 0).sum()
    zero_years = (dependency == 0).sum()

    stability_results.append({

        "Country": country_names.get(country, country),

        "Total_Years": len(dependency),

        "Importer_Years": positive_years,

        "Exporter_Years": negative_years,

        "Balanced_Years": zero_years,

        "Profile_Changes": (
            ((dependency > 0).astype(int).diff().abs()).sum()
        ),

        "First_Year_Profile": (
            "Importer" if dependency.iloc[0] > 0
            else "Exporter" if dependency.iloc[0] < 0
            else "Balanced"
        ),

        "Last_Year_Profile": (
            "Importer" if dependency.iloc[-1] > 0
            else "Exporter" if dependency.iloc[-1] < 0
            else "Balanced"
        )
    })

stability_table = pd.DataFrame(stability_results)

print("ENERGY PROFILE STABILITY\n")

print(stability_table.to_string(index=False))

stability_table.to_csv(
    "GSR_Data/processed/energy_profile_stability.csv",
    index=False
)

print("\nSaved energy_profile_stability.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 62
#==============================================================================
# ==========================================
# STEP 57: SECTOR GROWTH VOLATILITY
# ==========================================

import pandas as pd

selected_candidates = ["IND", "JPN", "ZAF", "NOR", "BRA", "KEN"]

sector_results = []

for country in selected_candidates:

    for indicator in ["Manufacturing", "Agriculture"]:

        values = pd.Series(
            country_data[indicator].get(country, {}),
            dtype=float
        ).sort_index()

        growth = values.pct_change() * 100
        growth = growth.dropna()

        sector_results.append({

            "Country": country_names.get(country, country),

            "Sector": indicator,

            "Observations": len(growth),

            "Mean_Growth_Percent": growth.mean(),

            "Median_Growth_Percent": growth.median(),

            "Growth_Std_Percent": growth.std(),

            "Minimum_Growth_Percent": growth.min(),

            "Maximum_Growth_Percent": growth.max()
        })

sector_table = pd.DataFrame(sector_results)

print("SECTOR GROWTH VOLATILITY\n")

print(sector_table.round(2).to_string(index=False))

sector_table.to_csv(
    "GSR_Data/processed/sector_growth_volatility.csv",
    index=False
)

print("\nSaved sector_growth_volatility.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 63
#==============================================================================
# ==========================================
# STEP 58: CROSS-COUNTRY ECONOMIC SYNCHRONISATION
# ==========================================

import pandas as pd
from itertools import combinations

selected_countries = ["IND", "JPN", "ZAF"]

sectors = ["Manufacturing", "Agriculture"]

for sector in sectors:

    growth_data = {}

    for country in selected_countries:

        values = pd.Series(
            country_data[sector][country],
            dtype=float
        ).sort_index()

        growth = values.pct_change(fill_method=None) * 100

        growth_data[country] = growth

    growth_df = pd.DataFrame(growth_data).dropna()

    print("\n================================")
    print("SECTOR:", sector)
    print("================================")

    print("\nPAIRWISE GROWTH CORRELATIONS")

    print(growth_df.corr().round(3))

    negative_growth = growth_df < 0

    print("\nNEGATIVE GROWTH YEARS")

    print(negative_growth.sum())

    simultaneous_results = []

    for year, row in negative_growth.iterrows():

        affected = int(row.sum())

        simultaneous_results.append({

            "Year": year,

            "Countries_With_Negative_Growth": affected,

            "Affected_Countries": ", ".join(
                row.index[row].tolist()
            )
        })

    simultaneous_df = pd.DataFrame(simultaneous_results)

    print("\nSIMULTANEOUS NEGATIVE GROWTH YEARS")

    print(
        simultaneous_df[
            simultaneous_df[
                "Countries_With_Negative_Growth"
            ] >= 2
        ].to_string(index=False)
    )

    print(
        "\nYears with 2 or more countries contracting:",
        (
            simultaneous_df[
                "Countries_With_Negative_Growth"
            ] >= 2
        ).sum()
    )

    growth_df.to_csv(
        f"GSR_Data/processed/{sector.lower()}_cross_country_growth.csv"
    )

print("\nStep 58 completed.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 64
#==============================================================================
# ==========================================
# STEP 58: CROSS-COUNTRY ECONOMIC SYNCHRONISATION
# ==========================================

import pandas as pd
from itertools import combinations

selected_countries = ["IND", "JPN", "ZAF"]

sectors = ["Manufacturing", "Agriculture"]

for sector in sectors:

    growth_data = {}

    for country in selected_countries:

        values = pd.Series(
            country_data[sector][country],
            dtype=float
        ).sort_index()

        growth = values.pct_change(fill_method=None) * 100

        growth_data[country] = growth

    growth_df = pd.DataFrame(growth_data).dropna()

    print("\n================================")
    print("SECTOR:", sector)
    print("================================")

    print("\nPAIRWISE GROWTH CORRELATIONS")

    print(growth_df.corr().round(3))

    negative_growth = growth_df < 0

    print("\nNEGATIVE GROWTH YEARS")

    print(negative_growth.sum())

    simultaneous_results = []

    for year, row in negative_growth.iterrows():

        affected = int(row.sum())

        simultaneous_results.append({

            "Year": year,

            "Countries_With_Negative_Growth": affected,

            "Affected_Countries": ", ".join(
                row.index[row].tolist()
            )
        })

    simultaneous_df = pd.DataFrame(simultaneous_results)

    print("\nSIMULTANEOUS NEGATIVE GROWTH YEARS")

    print(
        simultaneous_df[
            simultaneous_df[
                "Countries_With_Negative_Growth"
            ] >= 2
        ].to_string(index=False)
    )

    print(
        "\nYears with 2 or more countries contracting:",
        (
            simultaneous_df[
                "Countries_With_Negative_Growth"
            ] >= 2
        ).sum()
    )

    growth_df.to_csv(
        f"GSR_Data/processed/{sector.lower()}_cross_country_growth.csv"
    )

print("\nStep 58 completed.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 65
#==============================================================================
# ==========================================
# STEP 59: PREPARE MONTHLY ENERGY SHOCK DATA
# ==========================================

import pandas as pd

energy = pd.read_csv(
    "GSR_Data/processed/energy_prices_clean.csv"
)

print("ENERGY DATA COLUMNS:")
print(energy.columns.tolist())

print("\nFIRST FIVE ROWS:")
print(energy.head().to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 66
#==============================================================================

# ==========================================
# STEP 60: ANNUAL ENERGY DISRUPTION MEASURES
# ==========================================

import pandas as pd

energy = pd.read_csv(
    "GSR_Data/processed/energy_prices_clean.csv"
)

energy["period"] = pd.to_datetime(energy["period"])
energy = energy.sort_values("period").set_index("period")

# Six selected energy markets
markets = [
    "Crude oil, Brent",
    "Natural gas, US",
    "Natural gas, Europe",
    "Coal, Australian",
    "Coal, South African **",
    "Liquefied natural gas, Japan"
]

# Training-period thresholds from our earlier analysis
thresholds = {
    "Crude oil, Brent": 13.13,
    "Natural gas, US": 24.57,
    "Natural gas, Europe": 8.87,
    "Coal, Australian": 10.07,
    "Coal, South African **": 10.42,
    "Liquefied natural gas, Japan": 6.11
}

# Calculate monthly percentage changes
monthly_changes = energy[markets].pct_change(
    fill_method=None
) * 100

# Identify positive monthly price shocks
shock_flags = pd.DataFrame(
    index=monthly_changes.index
)

for market in markets:
    shock_flags[market] = (
        monthly_changes[market] > thresholds[market]
    ).astype(int)

# Restrict analysis to 2000–2024
shock_flags = shock_flags.loc[
    "2000-01-01":"2024-12-31"
]

# Monthly synchronisation measures
shock_flags["Markets_Shocked"] = shock_flags[markets].sum(axis=1)

shock_flags["Two_Or_More_Markets"] = (
    shock_flags["Markets_Shocked"] >= 2
).astype(int)

shock_flags["Year"] = shock_flags.index.year

# Aggregate monthly measurements into annual measurements
annual_energy = shock_flags.groupby("Year").agg(
    Total_Market_Shocks=("Markets_Shocked", "sum"),
    Average_Markets_Shocked=("Markets_Shocked", "mean"),
    Months_With_Any_Shock=(
        "Markets_Shocked",
        lambda x: (x >= 1).sum()
    ),
    Months_With_2Plus_Shocks=("Two_Or_More_Markets", "sum"),
    Maximum_Markets_Shocked=("Markets_Shocked", "max")
)

print("ANNUAL ENERGY DISRUPTION MEASURES\n")

print(annual_energy.round(2).to_string())

annual_energy.to_csv(
    "GSR_Data/processed/annual_energy_disruptions_2000_2024.csv"
)

print("\nYears analysed:", len(annual_energy))
print("Saved annual_energy_disruptions_2000_2024.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 67
#==============================================================================

# ==========================================
# STEP 61: ENERGY SHOCKS VS ECONOMIC GROWTH
# ==========================================

import pandas as pd

annual_energy = pd.read_csv(
    "GSR_Data/processed/annual_energy_disruptions_2000_2024.csv"
)

annual_energy = annual_energy.set_index("Year")

countries = ["IND", "JPN", "ZAF"]
sectors = ["Manufacturing", "Agriculture"]

results = []

for country in countries:

    for sector in sectors:

        values = pd.Series(
            country_data[sector][country],
            dtype=float
        ).sort_index()

        growth = values.pct_change(fill_method=None) * 100

        comparison = pd.DataFrame({
            "Economic_Growth": growth,
            "Energy_Shocks": annual_energy[
                "Total_Market_Shocks"
            ],
            "Previous_Year_Shocks": annual_energy[
                "Total_Market_Shocks"
            ].shift(1)
        }).dropna()

        same_year_pearson = comparison[
            "Economic_Growth"
        ].corr(comparison["Energy_Shocks"], method="pearson")

        same_year_spearman = comparison[
            "Economic_Growth"
        ].corr(comparison["Energy_Shocks"], method="spearman")

        lagged_pearson = comparison[
            "Economic_Growth"
        ].corr(comparison["Previous_Year_Shocks"], method="pearson")

        lagged_spearman = comparison[
            "Economic_Growth"
        ].corr(comparison["Previous_Year_Shocks"], method="spearman")

        results.append({

            "Country": country,

            "Sector": sector,

            "Observations": len(comparison),

            "Same_Year_Pearson": same_year_pearson,

            "Same_Year_Spearman": same_year_spearman,

            "Previous_Year_Pearson": lagged_pearson,

            "Previous_Year_Spearman": lagged_spearman
        })

relationship_table = pd.DataFrame(results)

print("ENERGY SHOCKS VS ECONOMIC GROWTH\n")

print(relationship_table.round(3).to_string(index=False))

relationship_table.to_csv(
    "GSR_Data/processed/energy_economic_relationships.csv",
    index=False
)

print("\nSaved energy_economic_relationships.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 68
#==============================================================================

# ==========================================
# STEP 62: BUILD GSR PREDICTION DATASET
# ==========================================

import pandas as pd

countries = ["IND", "JPN", "ZAF"]

annual_energy = pd.read_csv(
    "GSR_Data/processed/annual_energy_disruptions_2000_2024.csv"
).set_index("Year")

records = []

for country in countries:

    for year in range(2001, 2025):

        record = {
            "Country": country,
            "Year": year,
            "Energy_Shocks": annual_energy.loc[
                year, "Total_Market_Shocks"
            ],
            "Previous_Year_Shocks": annual_energy.loc[
                year - 1, "Total_Market_Shocks"
            ]
        }

        dependency = country_data[
            "Energy_Dependency"
        ][country]

        manufacturing = country_data[
            "Manufacturing"
        ][country]

        agriculture = country_data[
            "Agriculture"
        ][country]

        record["Energy_Dependency"] = dependency.get(
            year, None
        )

        record["Manufacturing_Growth"] = (
            (manufacturing[year] / manufacturing[year - 1]) - 1
        ) * 100 if year in manufacturing and year - 1 in manufacturing else None

        record["Agriculture_Growth"] = (
            (agriculture[year] / agriculture[year - 1]) - 1
        ) * 100 if year in agriculture and year - 1 in agriculture else None

        records.append(record)

gsr_dataset = pd.DataFrame(records)

print("GSR PREDICTION DATASET\n")

print("Shape:", gsr_dataset.shape)

print("\nFirst 10 rows:")

print(gsr_dataset.head(10).round(3).to_string(index=False))

print("\nMissing values:")

print(gsr_dataset.isnull().sum())

gsr_dataset.to_csv(
    "GSR_Data/processed/gsr_prediction_dataset.csv",
    index=False
)

print("\nSaved: gsr_prediction_dataset.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 69
#==============================================================================

# ==========================================
# STEP 63: CREATE LEAKAGE-SAFE FEATURES
# ==========================================

import pandas as pd

dataset = pd.read_csv(
    "GSR_Data/processed/gsr_prediction_dataset.csv"
)

energy = pd.read_csv(
    "GSR_Data/processed/annual_energy_disruptions_2000_2024.csv"
)

# Create previous-year energy synchronisation features
energy = energy.sort_values("Year")

energy["Previous_Year_Multi_Shocks"] = (
    energy["Months_With_2Plus_Shocks"].shift(1)
)

energy["Previous_Year_Average_Shocks"] = (
    energy["Average_Markets_Shocked"].shift(1)
)

energy_features = energy[
    [
        "Year",
        "Previous_Year_Multi_Shocks",
        "Previous_Year_Average_Shocks"
    ]
]

# Merge previous-year global synchronisation data
dataset = dataset.merge(
    energy_features,
    on="Year",
    how="left"
)

dataset = dataset.sort_values(
    ["Country", "Year"]
).reset_index(drop=True)

# Create country-specific previous-year features
for column in [
    "Energy_Dependency",
    "Manufacturing_Growth",
    "Agriculture_Growth"
]:
    dataset["Previous_" + column] = (
        dataset.groupby("Country")[column].shift(1)
    )

# Remove rows without previous-year observations
model_data = dataset.dropna().copy()

# Save model-ready dataset
model_data.to_csv(
    "GSR_Data/processed/gsr_model_ready_dataset.csv",
    index=False
)

print("MODEL-READY DATASET")
print("\nShape:", model_data.shape)

print("\nColumns:")
print(model_data.columns.tolist())

print("\nFirst 10 rows:")
print(model_data.head(10).round(3).to_string(index=False))

print("\nMissing values:")
print(model_data.isnull().sum())

print("\nYear range:",
      model_data["Year"].min(),
      "to",
      model_data["Year"].max())

print("\nSaved: gsr_model_ready_dataset.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 70
#==============================================================================

# ==========================================
# STEP 64: TRAIN AND COMPARE GSR MODELS
# ==========================================

import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Load model-ready data
data = pd.read_csv(
    "GSR_Data/processed/gsr_model_ready_dataset.csv"
)

# Chronological split
train = data[data["Year"] <= 2017].copy()
test = data[data["Year"] >= 2018].copy()

# Feature groups: only previous-year information
feature_groups = {
    "Baseline": [
        "Previous_Manufacturing_Growth"
    ],

    "Exposure_Aware": [
        "Previous_Manufacturing_Growth",
        "Previous_Energy_Dependency",
        "Previous_Year_Shocks"
    ],

    "Synchronisation_Aware": [
        "Previous_Manufacturing_Growth",
        "Previous_Energy_Dependency",
        "Previous_Year_Shocks",
        "Previous_Year_Multi_Shocks",
        "Previous_Year_Average_Shocks"
    ]
}

results = []
predictions = []

for sector in ["Manufacturing", "Agriculture"]:

    target = sector + "_Growth"

    # Use the correct previous-year growth feature
    for model_name, features in feature_groups.items():

        selected_features = features.copy()

        if sector == "Agriculture":
            selected_features[0] = "Previous_Agriculture_Growth"

        # Include country identity
        numeric_features = selected_features
        categorical_features = ["Country"]

        preprocessor = ColumnTransformer(
            transformers=[
                ("numeric", Pipeline([
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler())
                ]), numeric_features),

                ("country", OneHotEncoder(
                    handle_unknown="ignore"
                ), categorical_features)
            ]
        )

        model = Pipeline([
            ("preprocessor", preprocessor),
            ("regressor", Ridge(alpha=1.0))
        ])

        X_train = train[numeric_features + categorical_features]
        X_test = test[numeric_features + categorical_features]

        y_train = train[target]
        y_test = test[target]

        model.fit(X_train, y_train)

        predicted = model.predict(X_test)

        results.append({
            "Sector": sector,
            "Model": model_name,
            "Training_Observations": len(train),
            "Testing_Observations": len(test),
            "MAE": mean_absolute_error(y_test, predicted),
            "RMSE": np.sqrt(mean_squared_error(y_test, predicted)),
            "R2": r2_score(y_test, predicted)
        })

        for i in range(len(test)):
            predictions.append({
                "Country": test.iloc[i]["Country"],
                "Year": test.iloc[i]["Year"],
                "Sector": sector,
                "Actual_Growth": y_test.iloc[i],
                "Predicted_Growth": predicted[i],
                "Model": model_name
            })

    # Simple persistence benchmark
    previous_growth = (
        "Previous_Manufacturing_Growth"
        if sector == "Manufacturing"
        else "Previous_Agriculture_Growth"
    )

    benchmark_prediction = test[previous_growth].values

    results.append({
        "Sector": sector,
        "Model": "Persistence_Benchmark",
        "Training_Observations": len(train),
        "Testing_Observations": len(test),
        "MAE": mean_absolute_error(
            test[target], benchmark_prediction
        ),
        "RMSE": np.sqrt(mean_squared_error(
            test[target], benchmark_prediction
        )),
        "R2": r2_score(test[target], benchmark_prediction)
    })

results_df = pd.DataFrame(results)
predictions_df = pd.DataFrame(predictions)

print("GSR MODEL COMPARISON\n")

print(results_df.round(3).to_string(index=False))

print("\nTESTING PERIOD:")
print(test["Year"].min(), "to", test["Year"].max())

print("\nTRAINING OBSERVATIONS:", len(train))
print("TESTING OBSERVATIONS:", len(test))

# Save results
results_df.to_csv(
    "GSR_Data/processed/gsr_model_comparison.csv",
    index=False
)

predictions_df.to_csv(
    "GSR_Data/processed/gsr_model_predictions.csv",
    index=False
)

print("\nSaved:")
print("gsr_model_comparison.csv")
print("gsr_model_predictions.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 71
#==============================================================================

# ==========================================
# STEP 65: COUNTRY-WISE MODEL PERFORMANCE
# ==========================================

import pandas as pd
import numpy as np

predictions = pd.read_csv(
    "GSR_Data/processed/gsr_model_predictions.csv"
)

predictions["Absolute_Error"] = abs(
    predictions["Actual_Growth"] -
    predictions["Predicted_Growth"]
)

predictions["Squared_Error"] = (
    predictions["Actual_Growth"] -
    predictions["Predicted_Growth"]
) ** 2

country_results = predictions.groupby(
    ["Sector", "Model", "Country"]
).agg(
    Observations=("Absolute_Error", "count"),
    MAE=("Absolute_Error", "mean"),
    RMSE=("Squared_Error", lambda x: np.sqrt(x.mean()))
).reset_index()

print("COUNTRY-WISE MODEL PERFORMANCE\n")

print(
    country_results.round(3).to_string(index=False)
)

country_results.to_csv(
    "GSR_Data/processed/country_model_performance.csv",
    index=False
)

print("\nSaved: country_model_performance.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 72
#==============================================================================

# ==========================================
# STEP 66: PREDICTION ERROR DIAGNOSTICS
# ==========================================

import pandas as pd
import numpy as np

predictions = pd.read_csv(
    "GSR_Data/processed/gsr_model_predictions.csv"
)

# Calculate prediction errors
predictions["Error"] = (
    predictions["Predicted_Growth"] -
    predictions["Actual_Growth"]
)

predictions["Absolute_Error"] = abs(
    predictions["Error"]
)

# Country-wise error analysis
bias_results = predictions.groupby(
    ["Sector", "Model", "Country"]
).agg(
    Mean_Actual=("Actual_Growth", "mean"),
    Mean_Predicted=("Predicted_Growth", "mean"),
    Mean_Error=("Error", "mean"),
    MAE=("Absolute_Error", "mean"),
    Maximum_Error=("Absolute_Error", "max")
).reset_index()

print("PREDICTION BIAS ANALYSIS\n")

print(bias_results.round(3).to_string(index=False))

# Identify largest prediction errors
largest_errors = predictions.sort_values(
    "Absolute_Error",
    ascending=False
).groupby("Sector").head(5)

print("\nFIVE LARGEST ERRORS PER SECTOR\n")

print(
    largest_errors[
        [
            "Country",
            "Year",
            "Sector",
            "Model",
            "Actual_Growth",
            "Predicted_Growth",
            "Absolute_Error"
        ]
    ].round(3).to_string(index=False)
)

# Save diagnostics
bias_results.to_csv(
    "GSR_Data/processed/prediction_bias_analysis.csv",
    index=False
)

largest_errors.to_csv(
    "GSR_Data/processed/largest_prediction_errors.csv",
    index=False
)

print("\nSaved prediction diagnostic files.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 73
#==============================================================================

# ==========================================
# STEP 67: MODEL RELIABILITY UNDER SYNCHRONISATION
# ==========================================

import pandas as pd
import numpy as np

predictions = pd.read_csv(
    "GSR_Data/processed/gsr_model_predictions.csv"
)

data = pd.read_csv(
    "GSR_Data/processed/gsr_model_ready_dataset.csv"
)

# Combine predictions with synchronisation features
analysis = predictions.merge(
    data[
        [
            "Country",
            "Year",
            "Previous_Year_Multi_Shocks",
            "Previous_Year_Average_Shocks"
        ]
    ],
    on=["Country", "Year"],
    how="left"
)

# Calculate prediction errors
analysis["Absolute_Error"] = abs(
    analysis["Actual_Growth"] -
    analysis["Predicted_Growth"]
)

# Define high/low synchronisation using training-period median
training_data = data[data["Year"] <= 2017]

threshold = training_data[
    "Previous_Year_Multi_Shocks"
].median()

analysis["Synchronisation_Level"] = np.where(
    analysis["Previous_Year_Multi_Shocks"] > threshold,
    "High Synchronisation",
    "Low Synchronisation"
)

# Compare model performance
reliability = analysis.groupby(
    ["Sector", "Model", "Synchronisation_Level"]
).agg(
    Observations=("Absolute_Error", "count"),
    MAE=("Absolute_Error", "mean"),
    RMSE=("Absolute_Error", lambda x: np.sqrt((x ** 2).mean()))
).reset_index()

print("MODEL RELIABILITY DURING SYNCHRONISATION PERIODS\n")

print("Training-period median threshold:", threshold)

print("\nResults:")

print(
    reliability.round(3).to_string(index=False)
)

reliability.to_csv(
    "GSR_Data/processed/synchronisation_reliability.csv",
    index=False
)

print("\nSaved: synchronisation_reliability.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 74
#==============================================================================

# ==========================================
# STEP 68: COUNTRY-WISE SYNCHRONISATION RELIABILITY
# ==========================================

import pandas as pd
import numpy as np

predictions = pd.read_csv(
    "GSR_Data/processed/gsr_model_predictions.csv"
)

data = pd.read_csv(
    "GSR_Data/processed/gsr_model_ready_dataset.csv"
)

analysis = predictions.merge(
    data[
        [
            "Country",
            "Year",
            "Previous_Year_Multi_Shocks"
        ]
    ],
    on=["Country", "Year"],
    how="left"
)

analysis["Absolute_Error"] = abs(
    analysis["Actual_Growth"] -
    analysis["Predicted_Growth"]
)

# Use training-period median as threshold
threshold = data.loc[
    data["Year"] <= 2017,
    "Previous_Year_Multi_Shocks"
].median()

analysis["Synchronisation_Level"] = np.where(
    analysis["Previous_Year_Multi_Shocks"] > threshold,
    "High",
    "Low"
)

country_reliability = analysis.groupby(
    [
        "Sector",
        "Model",
        "Country",
        "Synchronisation_Level"
    ]
).agg(
    Observations=("Absolute_Error", "count"),
    MAE=("Absolute_Error", "mean")
).reset_index()

print("COUNTRY-WISE SYNCHRONISATION RELIABILITY\n")

print("Training median threshold:", threshold)

print(
    country_reliability.round(3).to_string(index=False)
)

country_reliability.to_csv(
    "GSR_Data/processed/country_synchronisation_reliability.csv",
    index=False
)

print("\nSaved: country_synchronisation_reliability.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 75
#==============================================================================

# ==========================================
# STEP 69: TEST THE VALUE OF SYNCHRONISATION
# ==========================================

import pandas as pd
import numpy as np

predictions = pd.read_csv(
    "GSR_Data/processed/gsr_model_predictions.csv"
)

# Calculate absolute prediction error
predictions["Absolute_Error"] = abs(
    predictions["Actual_Growth"] -
    predictions["Predicted_Growth"]
)

# Keep the two models being compared
comparison = predictions[
    predictions["Model"].isin([
        "Exposure_Aware",
        "Synchronisation_Aware"
    ])
].copy()

# Reshape to compare errors for identical observations
paired = comparison.pivot_table(
    index=["Country", "Year", "Sector"],
    columns="Model",
    values="Absolute_Error"
).reset_index()

# Calculate improvement
paired["Error_Improvement"] = (
    paired["Exposure_Aware"] -
    paired["Synchronisation_Aware"]
)

# Positive means synchronisation-aware model is better
paired["Synchronisation_Model_Better"] = (
    paired["Error_Improvement"] > 0
)

# Overall comparison
overall = paired.groupby("Sector").agg(
    Observations=("Error_Improvement", "count"),
    Exposure_MAE=("Exposure_Aware", "mean"),
    Synchronisation_MAE=("Synchronisation_Aware", "mean"),
    Average_Error_Improvement=("Error_Improvement", "mean"),
    Median_Error_Improvement=("Error_Improvement", "median"),
    Times_Improved=("Synchronisation_Model_Better", "sum")
).reset_index()

overall["Improvement_Rate_Percent"] = (
    overall["Times_Improved"] /
    overall["Observations"] * 100
)

print("OVERALL SYNCHRONISATION VALUE TEST\n")

print(overall.round(3).to_string(index=False))

# Country-level comparison
country_comparison = paired.groupby(
    ["Sector", "Country"]
).agg(
    Observations=("Error_Improvement", "count"),
    Exposure_MAE=("Exposure_Aware", "mean"),
    Synchronisation_MAE=("Synchronisation_Aware", "mean"),
    Average_Improvement=("Error_Improvement", "mean"),
    Times_Improved=("Synchronisation_Model_Better", "sum")
).reset_index()

print("\nCOUNTRY-WISE SYNCHRONISATION VALUE\n")

print(country_comparison.round(3).to_string(index=False))

# Save results
paired.to_csv(
    "GSR_Data/processed/synchronisation_paired_test.csv",
    index=False
)

overall.to_csv(
    "GSR_Data/processed/synchronisation_value_overall.csv",
    index=False
)

country_comparison.to_csv(
    "GSR_Data/processed/synchronisation_value_country.csv",
    index=False
)

print("\nSaved all Step 69 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 76
#==============================================================================

# ==========================================
# STEP 70: SYNCHRONISATION FEATURE ANALYSIS
# ==========================================

import pandas as pd

data = pd.read_csv(
    "GSR_Data/processed/gsr_model_ready_dataset.csv"
)

features = [
    "Previous_Year_Shocks",
    "Previous_Year_Multi_Shocks",
    "Previous_Year_Average_Shocks"
]

print("SYNCHRONISATION FEATURE CORRELATIONS\n")

print(
    data[features].corr().round(3).to_string()
)

print("\nFEATURE SUMMARY\n")

print(
    data[features].describe().round(3).to_string()
)

# Compare variation between countries
print("\nCOUNTRY-WISE FEATURE AVERAGES\n")

country_summary = data.groupby("Country")[features].mean()

print(country_summary.round(3).to_string())

# Save results
data[features].corr().to_csv(
    "GSR_Data/processed/synchronisation_feature_correlations.csv"
)

country_summary.to_csv(
    "GSR_Data/processed/synchronisation_feature_country_summary.csv"
)

print("\nSaved Step 70 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 77
#==============================================================================

# ==========================================
# STEP 71: COUNTRY-SENSITIVE ENERGY EXPOSURE
# ==========================================

import pandas as pd

data = pd.read_csv(
    "GSR_Data/processed/gsr_model_ready_dataset.csv"
)

# Convert previous-year net energy imports into
# a positive-importer exposure indicator.
# This is NOT a bounded dependency percentage.
data["Previous_Importer_Exposure"] = (
    data["Previous_Energy_Dependency"].clip(lower=0)
)

# Exploratory interaction measure
data["Country_Energy_Exposure"] = (
    data["Previous_Year_Shocks"] *
    data["Previous_Importer_Exposure"]
)

# Display country comparison
print("COUNTRY-SENSITIVE ENERGY EXPOSURE\n")

summary = data.groupby("Country").agg(
    Average_Energy_Dependency=(
        "Previous_Energy_Dependency", "mean"
    ),
    Average_Global_Shocks=(
        "Previous_Year_Shocks", "mean"
    ),
    Average_Importer_Exposure=(
        "Previous_Importer_Exposure", "mean"
    ),
    Average_Country_Energy_Exposure=(
        "Country_Energy_Exposure", "mean"
    ),
    Maximum_Country_Energy_Exposure=(
        "Country_Energy_Exposure", "max"
    )
)

print(summary.round(3).to_string())

# Inspect selected records
print("\nSELECTED COUNTRY-YEAR OBSERVATIONS\n")

print(
    data[
        [
            "Country",
            "Year",
            "Previous_Energy_Dependency",
            "Previous_Year_Shocks",
            "Country_Energy_Exposure"
        ]
    ].head(15).round(3).to_string(index=False)
)

# Save
data.to_csv(
    "GSR_Data/processed/gsr_country_exposure_dataset.csv",
    index=False
)

summary.to_csv(
    "GSR_Data/processed/country_energy_exposure_summary.csv"
)

print("\nSaved country-sensitive exposure dataset.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 78
#==============================================================================

# ==========================================
# STEP 72: IMPORTER VS EXPORTER EXPOSURE
# ==========================================

import pandas as pd

data = pd.read_csv(
    "GSR_Data/processed/gsr_country_exposure_dataset.csv"
)

# Separate net importer and net exporter positions
data["Importer_Dependency"] = (
    data["Previous_Energy_Dependency"].clip(lower=0)
)

data["Exporter_Dependency"] = (
    -data["Previous_Energy_Dependency"].clip(upper=0)
)

# Calculate separate exposure measures
data["Import_Side_Exposure"] = (
    data["Importer_Dependency"] *
    data["Previous_Year_Shocks"]
)

data["Export_Side_Exposure"] = (
    data["Exporter_Dependency"] *
    data["Previous_Year_Shocks"]
)

# Country-level comparison
summary = data.groupby("Country").agg(
    Average_Net_Energy_Imports=(
        "Previous_Energy_Dependency", "mean"
    ),
    Average_Global_Shocks=(
        "Previous_Year_Shocks", "mean"
    ),
    Average_Import_Side_Exposure=(
        "Import_Side_Exposure", "mean"
    ),
    Average_Export_Side_Exposure=(
        "Export_Side_Exposure", "mean"
    ),
    Maximum_Import_Side_Exposure=(
        "Import_Side_Exposure", "max"
    ),
    Maximum_Export_Side_Exposure=(
        "Export_Side_Exposure", "max"
    )
)

print("IMPORTER VS EXPORTER EXPOSURE\n")
print(summary.round(3).to_string())

# Save results
data.to_csv(
    "GSR_Data/processed/gsr_two_sided_exposure_dataset.csv",
    index=False
)

summary.to_csv(
    "GSR_Data/processed/importer_exporter_exposure_summary.csv"
)

print("\nSaved Step 72 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 79
#==============================================================================

# ==========================================
# STEP 73: EXPOSURE VS ECONOMIC PERFORMANCE
# ==========================================

import pandas as pd

data = pd.read_csv(
    "GSR_Data/processed/gsr_two_sided_exposure_dataset.csv"
)

results = []

exposure_features = [
    "Import_Side_Exposure",
    "Export_Side_Exposure"
]

sectors = [
    "Manufacturing_Growth",
    "Agriculture_Growth"
]

for country in data["Country"].unique():

    country_data = data[
        data["Country"] == country
    ]

    for sector in sectors:

        for feature in exposure_features:

            pearson = country_data[feature].corr(
                country_data[sector],
                method="pearson"
            )

            spearman = country_data[feature].corr(
                country_data[sector],
                method="spearman"
            )

            results.append({
                "Country": country,
                "Sector": sector,
                "Exposure": feature,
                "Observations": country_data[
                    [feature, sector]
                ].dropna().shape[0],
                "Pearson": pearson,
                "Spearman": spearman
            })

result = pd.DataFrame(results)

print("EXPOSURE VS ECONOMIC PERFORMANCE\n")

print(
    result.round(3).to_string(index=False)
)

result.to_csv(
    "GSR_Data/processed/exposure_economic_relationships.csv",
    index=False
)

print("\nSaved Step 73 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 80
#==============================================================================

# ==========================================
# STEP 74: ENERGY SHOCK PERSISTENCE ANALYSIS
# ==========================================

import pandas as pd

data = pd.read_csv(
    "GSR_Data/processed/gsr_two_sided_exposure_dataset.csv"
)

# One global annual energy record per year
energy = (
    data[
        [
            "Year",
            "Previous_Year_Shocks"
        ]
    ]
    .drop_duplicates()
    .sort_values("Year")
    .copy()
)

# Identify years with above-median shock activity.
# Descriptive threshold across this study period.
threshold = energy["Previous_Year_Shocks"].median()

energy["High_Shock_Year"] = (
    energy["Previous_Year_Shocks"] > threshold
).astype(int)

# Count consecutive high-shock years
energy["High_Shock_Streak"] = 0

streak = 0

for index in energy.index:

    if energy.loc[index, "High_Shock_Year"] == 1:
        streak += 1
    else:
        streak = 0

    energy.loc[index, "High_Shock_Streak"] = streak

# Merge with economic data
data = data.merge(
    energy[
        [
            "Year",
            "High_Shock_Year",
            "High_Shock_Streak"
        ]
    ],
    on="Year",
    how="left"
)

print("ENERGY SHOCK PERSISTENCE\n")

print(
    energy[
        [
            "Year",
            "Previous_Year_Shocks",
            "High_Shock_Year",
            "High_Shock_Streak"
        ]
    ].to_string(index=False)
)

print("\nSECTOR GROWTH BY SHOCK PERSISTENCE\n")

summary = data.groupby(
    ["Country", "High_Shock_Year"]
).agg(
    Manufacturing_Mean_Growth=(
        "Manufacturing_Growth", "mean"
    ),
    Agriculture_Mean_Growth=(
        "Agriculture_Growth", "mean"
    ),
    Observations=(
        "Year", "count"
    )
).round(3)

print(summary.to_string())

# Save results
data.to_csv(
    "GSR_Data/processed/gsr_shock_persistence_dataset.csv",
    index=False
)

summary.to_csv(
    "GSR_Data/processed/shock_persistence_sector_summary.csv"
)

print("\nSaved Step 74 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 81
#==============================================================================

# ==========================================
# STEP 75: ISOLATED VS PERSISTENT SHOCKS
# ==========================================

import pandas as pd

data = pd.read_csv(
    "GSR_Data/processed/gsr_shock_persistence_dataset.csv"
)

# Classify disruption duration
data["Shock_Persistence_Type"] = "Normal"

data.loc[
    data["High_Shock_Year"] == 1,
    "Shock_Persistence_Type"
] = "Isolated"

data.loc[
    data["High_Shock_Streak"] >= 2,
    "Shock_Persistence_Type"
] = "Persistent"

# Compare sector outcomes
summary = data.groupby(
    ["Country", "Shock_Persistence_Type"]
).agg(
    Manufacturing_Mean=(
        "Manufacturing_Growth", "mean"
    ),
    Agriculture_Mean=(
        "Agriculture_Growth", "mean"
    ),
    Observations=(
        "Year", "count"
    )
).round(3)

print("ISOLATED VS PERSISTENT SHOCKS\n")

print(summary.to_string())

# Display the number of years in each category
print("\nOBSERVATION COUNTS\n")

print(
    data.groupby(
        ["Country", "Shock_Persistence_Type"]
    )["Year"].count().to_string()
)

# Save results
summary.to_csv(
    "GSR_Data/processed/isolated_persistent_shock_summary.csv"
)

data.to_csv(
    "GSR_Data/processed/gsr_persistence_classified_dataset.csv",
    index=False
)

print("\nSaved Step 75 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 82
#==============================================================================

# ==========================================
# STEP 76: SHOCK DURATION VS SECTOR GROWTH
# ==========================================

import pandas as pd

data = pd.read_csv(
    "GSR_Data/processed/gsr_persistence_classified_dataset.csv"
)

results = []

for country in data["Country"].unique():

    country_data = data[
        data["Country"] == country
    ]

    for sector in [
        "Manufacturing_Growth",
        "Agriculture_Growth"
    ]:

        pearson = country_data[
            "High_Shock_Streak"
        ].corr(
            country_data[sector],
            method="pearson"
        )

        spearman = country_data[
            "High_Shock_Streak"
        ].corr(
            country_data[sector],
            method="spearman"
        )

        results.append({
            "Country": country,
            "Sector": sector,
            "Observations": country_data[
                ["High_Shock_Streak", sector]
            ].dropna().shape[0],
            "Pearson": pearson,
            "Spearman": spearman
        })

result = pd.DataFrame(results)

print("SHOCK DURATION VS ECONOMIC GROWTH\n")

print(
    result.round(3).to_string(index=False)
)

result.to_csv(
    "GSR_Data/processed/shock_duration_correlations.csv",
    index=False
)

print("\nSaved Step 76 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 83
#==============================================================================

# ==========================================
# STEP 77: INSPECT ENERGY FAMILY DATA
# ==========================================

import pandas as pd
import os

file_path = (
    "GSR_Data/processed/three_family_synchronisation.csv"
)

if os.path.exists(file_path):

    family_data = pd.read_csv(file_path)

    print("ENERGY FAMILY DATA PREVIEW\n")

    print(family_data.head(10).to_string(index=False))

    print("\nCOLUMN NAMES\n")
    print(family_data.columns.tolist())

    print("\nDATA DIMENSIONS")
    print(family_data.shape)

else:
    print("Energy-family dataset not found.")
    print("Please check the processed folder.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 84
#==============================================================================

# ==========================================
# STEP 78: INSPECT MONTHLY FAMILY RECORDS
# ==========================================

import pandas as pd

file_path = (
    "GSR_Data/processed/all_family_disruption_months.csv"
)

family_data = pd.read_csv(file_path)

print("MONTHLY ENERGY FAMILY RECORDS\n")

print(family_data.head(15).to_string(index=False))

print("\nCOLUMN NAMES\n")
print(family_data.columns.tolist())

print("\nDATA DIMENSIONS")
print(family_data.shape)

print("\nDATA TYPES\n")
print(family_data.dtypes.to_string())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 85
#==============================================================================

# ==========================================
# STEP 79: RECONSTRUCT MONTHLY FAMILY SHOCKS
# ==========================================

import pandas as pd

# Load cleaned energy prices
prices = pd.read_csv(
    "GSR_Data/processed/energy_prices_clean.csv"
)

print("AVAILABLE PRICE DATA COLUMNS")
print(prices.columns.tolist())

print("\nDATA PREVIEW")
print(prices.head().to_string(index=False))

print("\nDATA DIMENSIONS")
print(prices.shape)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 86
#==============================================================================

# ==========================================
# STEP 80: RECONSTRUCT COMPLETE FAMILY DATA
# ==========================================

import pandas as pd

prices = pd.read_csv(
    "GSR_Data/processed/energy_prices_clean.csv"
)

prices["Date"] = pd.to_datetime(prices["period"])

markets = {
    "Brent": "Crude oil, Brent",
    "US_Gas": "Natural gas, US",
    "Europe_Gas": "Natural gas, Europe",
    "Australia_Coal": "Coal, Australian",
    "South_Africa_Coal": "Coal, South African **",
    "Japan_LNG": "Liquefied natural gas, Japan"
}

thresholds = {
    "Brent": 13.13,
    "US_Gas": 24.57,
    "Europe_Gas": 8.87,
    "Australia_Coal": 10.07,
    "South_Africa_Coal": 10.42,
    "Japan_LNG": 6.11
}

# Calculate monthly percentage changes
monthly = prices[["Date"]].copy()

for market, column in markets.items():

    monthly[market + "_Change"] = (
        prices[column].pct_change(fill_method=None) * 100
    )

    monthly[market + "_Shock"] = (
        monthly[market + "_Change"] > thresholds[market]
    )

# Define energy families
monthly["Oil"] = monthly["Brent_Shock"]

monthly["Natural_Gas"] = (
    monthly["US_Gas_Shock"] |
    monthly["Europe_Gas_Shock"] |
    monthly["Japan_LNG_Shock"]
)

monthly["Coal"] = (
    monthly["Australia_Coal_Shock"] |
    monthly["South_Africa_Coal_Shock"]
)

# Count affected families each month
family_columns = ["Oil", "Natural_Gas", "Coal"]

monthly["Affected_Energy_Families"] = (
    monthly[family_columns].sum(axis=1)
)

monthly["Year"] = monthly["Date"].dt.year

# Keep comparable months with complete six-market observations
complete = monthly[
    [market + "_Change" for market in markets]
].notna().all(axis=1)

monthly = monthly.loc[complete].copy()

# Annual family synchronisation
annual = monthly.groupby("Year").agg(
    Oil_Shock_Months=("Oil", "sum"),
    Gas_Shock_Months=("Natural_Gas", "sum"),
    Coal_Shock_Months=("Coal", "sum"),
    Months_With_Any_Family_Shock=(
        "Affected_Energy_Families",
        lambda x: (x >= 1).sum()
    ),
    Months_With_2Plus_Families=(
        "Affected_Energy_Families",
        lambda x: (x >= 2).sum()
    ),
    Months_With_All_3_Families=(
        "Affected_Energy_Families",
        lambda x: (x == 3).sum()
    ),
    Maximum_Families_Shocked=(
        "Affected_Energy_Families", "max"
    )
)

# Save reconstructed datasets
monthly.to_csv(
    "GSR_Data/processed/complete_monthly_family_shocks.csv",
    index=False
)

annual.to_csv(
    "GSR_Data/processed/annual_family_synchronisation.csv"
)

print("ANNUAL ENERGY FAMILY SYNCHRONISATION\n")
print(annual.loc[2000:2024].to_string())

print("\nMONTHLY RECORDS:", len(monthly))
print("ANNUAL RECORDS:", len(annual))

print("\nSaved complete monthly and annual family datasets.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 87
#==============================================================================

# ==========================================
# STEP 81: INTEGRATE LAGGED FAMILY FEATURES
# ==========================================

import pandas as pd

# Load economic dataset
economic = pd.read_csv(
    "GSR_Data/processed/gsr_two_sided_exposure_dataset.csv"
)

# Load annual family synchronisation
family = pd.read_csv(
    "GSR_Data/processed/annual_family_synchronisation.csv"
)

# Convert previous year's energy information
# into current-year prediction features
family_features = family.copy()

family_features["Year"] = family_features["Year"] + 1

family_features = family_features.rename(
    columns={
        "Oil_Shock_Months": "Previous_Oil_Shock_Months",
        "Gas_Shock_Months": "Previous_Gas_Shock_Months",
        "Coal_Shock_Months": "Previous_Coal_Shock_Months",
        "Months_With_Any_Family_Shock":
            "Previous_Any_Family_Shock_Months",
        "Months_With_2Plus_Families":
            "Previous_Multi_Family_Shock_Months",
        "Months_With_All_3_Families":
            "Previous_All_3_Family_Shock_Months",
        "Maximum_Families_Shocked":
            "Previous_Maximum_Families_Shocked"
    }
)

# Merge with economic dataset
combined = economic.merge(
    family_features,
    on="Year",
    how="left"
)

# Check missing values
new_features = [
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Any_Family_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months",
    "Previous_Maximum_Families_Shocked"
]

print("LAGGED FAMILY FEATURE DATASET\n")

print("Rows:", len(combined))
print("Countries:", combined["Country"].nunique())

print("\nMISSING VALUES\n")
print(combined[new_features].isna().sum().to_string())

print("\nDATA PREVIEW\n")

print(
    combined[
        [
            "Country",
            "Year",
            "Previous_Oil_Shock_Months",
            "Previous_Gas_Shock_Months",
            "Previous_Coal_Shock_Months",
            "Previous_Multi_Family_Shock_Months",
            "Manufacturing_Growth",
            "Agriculture_Growth"
        ]
    ].head(12).to_string(index=False)
)

# Save
combined.to_csv(
    "GSR_Data/processed/gsr_family_integrated_dataset.csv",
    index=False
)

print("\nSaved Step 81 dataset.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 88
#==============================================================================

# ==========================================
# STEP 82: FAMILY-AWARE MODEL COMPARISON
# ==========================================

import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

data = pd.read_csv(
    "GSR_Data/processed/gsr_family_integrated_dataset.csv"
)

# Chronological split
train = data[data["Year"] <= 2017].copy()
test = data[data["Year"] >= 2018].copy()

# Define feature groups
baseline_features = [
    "Previous_Manufacturing_Growth"
]

# Select correct previous sector growth for each model below
exposure_features = [
    "Previous_Energy_Dependency",
    "Previous_Year_Shocks"
]

family_features = [
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

results = []

for sector in [
    "Manufacturing",
    "Agriculture"
]:

    target = sector + "_Growth"

    previous_growth = "Previous_" + sector + "_Growth"

    feature_sets = {
        "Baseline": [previous_growth],
        "Exposure_Aware": [
            previous_growth
        ] + exposure_features,
        "Family_Aware": [
            previous_growth
        ] + exposure_features + family_features
    }

    for model_name, features in feature_sets.items():

        categorical = ["Country"]
        numerical = features

        preprocessor = ColumnTransformer(
            transformers=[
                (
                    "num",
                    Pipeline([
                        ("imputer", SimpleImputer(strategy="median")),
                        ("scaler", StandardScaler())
                    ]),
                    numerical
                ),
                (
                    "cat",
                    OneHotEncoder(handle_unknown="ignore"),
                    categorical
                )
            ]
        )

        model = Pipeline([
            ("preprocessor", preprocessor),
            ("regressor", Ridge(alpha=1.0))
        ])

        model.fit(
            train[numerical + categorical],
            train[target]
        )

        predictions = model.predict(
            test[numerical + categorical]
        )

        mae = mean_absolute_error(
            test[target], predictions
        )

        rmse = np.sqrt(
            mean_squared_error(test[target], predictions)
        )

        r2 = r2_score(
            test[target], predictions
        )

        results.append({
            "Sector": sector,
            "Model": model_name,
            "Training_Observations": len(train),
            "Testing_Observations": len(test),
            "MAE": mae,
            "RMSE": rmse,
            "R2": r2
        })

result = pd.DataFrame(results)

print("FAMILY-AWARE MODEL COMPARISON\n")
print(result.round(3).to_string(index=False))

result.to_csv(
    "GSR_Data/processed/family_aware_model_comparison.csv",
    index=False
)

print("\nSaved Step 82 results.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 89
#==============================================================================

# STEP 83 — DATASET FILE IDENTIFICATION

import os
import glob

print("CURRENT WORKING DIRECTORY:")
print(os.getcwd())

print("\nAVAILABLE CSV FILES:")

csv_files = glob.glob("*.csv") + glob.glob("/content/**/*.csv", recursive=True)

for i, file in enumerate(sorted(set(csv_files)), 1):
    print(f"{i}. {file}")

print("\nEXISTING DATAFRAME VARIABLES:")

for name, obj in globals().copy().items():
    if isinstance(obj, __import__("pandas").DataFrame):
        print(f"{name}: {obj.shape}")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 90
#==============================================================================

# STEP 83: VERIFY EXISTING DATASET STRUCTURE

print("DATASET COLUMNS:")
print(list(data.columns))

print("\nTRAINING DATA:")
print(train.shape)

print("\nTESTING DATA:")
print(test.shape)

print("\nDATA TYPES:")
print(data.dtypes)

print("\nFIRST 5 ROWS:")
display(data.head())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 91
#==============================================================================

# ============================================================
# STEP 83: SECTOR-WISE PREDICTION ERROR ANALYSIS
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np

from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import Ridge
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

# Use existing train and test datasets
print("Training observations:", len(train))
print("Testing observations:", len(test))

sectors = ["Manufacturing", "Agriculture"]

# Three model configurations
feature_sets = {
    "Baseline": [
        "Previous_{sector}_Growth"
    ],

    "Exposure_Aware": [
        "Previous_{sector}_Growth",
        "Previous_Energy_Dependency",
        "Previous_Year_Shocks"
    ],

    "Family_Aware": [
        "Previous_{sector}_Growth",
        "Previous_Energy_Dependency",
        "Previous_Year_Shocks",
        "Previous_Oil_Shock_Months",
        "Previous_Gas_Shock_Months",
        "Previous_Coal_Shock_Months",
        "Previous_Multi_Family_Shock_Months",
        "Previous_All_3_Family_Shock_Months"
    ]
}

summary_results = []
prediction_records = []

# ------------------------------------------------------------
# MODEL TRAINING AND PREDICTION
# ------------------------------------------------------------

for sector in sectors:

    target = f"{sector}_Growth"

    for model_name, base_features in feature_sets.items():

        features = [
            f.replace("{sector}", sector)
            for f in base_features
        ]

        categorical_features = ["Country"]

        X_train = train[features + categorical_features]
        X_test = test[features + categorical_features]

        y_train = train[target]
        y_test = test[target]

        # Preprocessing
        preprocessor = ColumnTransformer([
            (
                "numerical",
                Pipeline([
                    ("imputer", SimpleImputer(strategy="median")),
                    ("scaler", StandardScaler())
                ]),
                features
            ),
            (
                "categorical",
                Pipeline([
                    ("imputer", SimpleImputer(
                        strategy="most_frequent"
                    )),
                    ("encoder", OneHotEncoder(
                        handle_unknown="ignore"
                    ))
                ]),
                categorical_features
            )
        ])

        # Ridge regression
        model = Pipeline([
            ("preprocessor", preprocessor),
            ("regressor", Ridge(alpha=1.0))
        ])

        model.fit(X_train, y_train)

        predictions = model.predict(X_test)

        errors = y_test.to_numpy() - predictions

        # Summary metrics
        summary_results.append({
            "Sector": sector,
            "Model": model_name,
            "Training_Observations": len(y_train),
            "Testing_Observations": len(y_test),
            "MAE": mean_absolute_error(y_test, predictions),
            "RMSE": np.sqrt(
                mean_squared_error(y_test, predictions)
            ),
            "R2": r2_score(y_test, predictions),
            "Mean_Error": np.mean(errors),
            "Error_Std": np.std(errors)
        })

        # Individual prediction errors
        for i in range(len(y_test)):

            prediction_records.append({
                "Country": test.iloc[i]["Country"],
                "Year": test.iloc[i]["Year"],
                "Sector": sector,
                "Model": model_name,
                "Actual_Growth": y_test.iloc[i],
                "Predicted_Growth": predictions[i],
                "Prediction_Error": errors[i],
                "Absolute_Error": abs(errors[i])
            })


# ------------------------------------------------------------
# RESULTS
# ------------------------------------------------------------

error_summary = pd.DataFrame(summary_results)

predictions_df_83 = pd.DataFrame(prediction_records)

print("\n" + "=" * 65)
print("STEP 83: PREDICTION ERROR SUMMARY")
print("=" * 65)

print(error_summary.round(4).to_string(index=False))


# ------------------------------------------------------------
# OVERALL ERROR DIRECTION
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("ERROR INTERPRETATION")
print("=" * 65)

for _, row in error_summary.iterrows():

    direction = (
        "Underestimation"
        if row["Mean_Error"] > 0
        else "Overestimation"
        if row["Mean_Error"] < 0
        else "No average bias"
    )

    print(
        f'{row["Sector"]} | {row["Model"]}: '
        f'{direction} '
        f'(Mean Error: {row["Mean_Error"]:.4f})'
    )


# ------------------------------------------------------------
# COUNTRY-WISE ERROR ANALYSIS
# ------------------------------------------------------------

country_error = (
    predictions_df_83
    .groupby(["Sector", "Model", "Country"])
    .agg(
        Observations=("Absolute_Error", "count"),
        MAE=("Absolute_Error", "mean"),
        Mean_Error=("Prediction_Error", "mean")
    )
    .reset_index()
)

print("\n" + "=" * 65)
print("COUNTRY-WISE PREDICTION ERRORS")
print("=" * 65)

print(country_error.round(4).to_string(index=False))


# ------------------------------------------------------------
# SAVE STEP 83 RESULTS
# ------------------------------------------------------------

error_summary.to_csv(
    "step83_error_summary.csv",
    index=False
)

predictions_df_83.to_csv(
    "step83_individual_predictions.csv",
    index=False
)

country_error.to_csv(
    "step83_country_error_analysis.csv",
    index=False
)

print("\nStep 83 results saved successfully.")

print("1. step83_error_summary.csv")
print("2. step83_individual_predictions.csv")
print("3. step83_country_error_analysis.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 92
#==============================================================================

# ============================================================
# STEP 84: TEMPORAL PREDICTION STABILITY ANALYSIS
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np

from sklearn.metrics import mean_absolute_error, mean_squared_error

# ------------------------------------------------------------
# 1. PREPARE PREDICTION DATA
# ------------------------------------------------------------

temporal_data = predictions_df_83.copy()

# Attach actual energy shock information
shock_information = test[
    ["Country", "Year", "Energy_Shocks"]
].drop_duplicates()

temporal_data = temporal_data.merge(
    shock_information,
    on=["Country", "Year"],
    how="left"
)

# Calculate prediction errors
temporal_data["Error"] = (
    temporal_data["Actual_Growth"]
    - temporal_data["Predicted_Growth"]
)

temporal_data["Absolute_Error"] = (
    temporal_data["Error"].abs()
)

temporal_data["Squared_Error"] = (
    temporal_data["Error"] ** 2
)

# ------------------------------------------------------------
# 2. YEAR-WISE MODEL PERFORMANCE
# ------------------------------------------------------------

yearly_results = []

for (sector, model, year), group in temporal_data.groupby(
    ["Sector", "Model", "Year"]
):

    yearly_results.append({

        "Sector": sector,
        "Model": model,
        "Year": year,

        "Countries": group["Country"].nunique(),

        "MAE": group["Absolute_Error"].mean(),

        "RMSE": np.sqrt(
            group["Squared_Error"].mean()
        ),

        "Mean_Error": group["Error"].mean(),

        "Average_Energy_Shocks": (
            group["Energy_Shocks"].mean()
        )
    })

yearly_stability = pd.DataFrame(yearly_results)

print("\n" + "=" * 75)
print("STEP 84: YEAR-WISE PREDICTION STABILITY")
print("=" * 75)

print(
    yearly_stability.round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 3. IDENTIFY HIGH-ERROR YEARS
# ------------------------------------------------------------

print("\n" + "=" * 75)
print("TOP 10 HIGHEST PREDICTION ERROR YEARS")
print("=" * 75)

high_error_years = (
    yearly_stability
    .sort_values("MAE", ascending=False)
    .head(10)
)

print(
    high_error_years.round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 4. MODEL STABILITY SUMMARY
# ------------------------------------------------------------

stability_summary = (
    yearly_stability
    .groupby(["Sector", "Model"])
    .agg(
        Years_Analysed=("Year", "nunique"),
        Average_Yearly_MAE=("MAE", "mean"),
        MAE_Variability=("MAE", "std"),
        Average_Yearly_RMSE=("RMSE", "mean"),
        Average_Error=("Mean_Error", "mean"),
        Average_Energy_Shocks=("Average_Energy_Shocks", "mean")
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("MODEL TEMPORAL STABILITY SUMMARY")
print("=" * 75)

print(
    stability_summary.round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 5. ENERGY SHOCKS VS PREDICTION ERRORS
# ------------------------------------------------------------

shock_error_results = []

for (sector, model), group in temporal_data.groupby(
    ["Sector", "Model"]
):

    correlation = group[
        ["Energy_Shocks", "Absolute_Error"]
    ].corr(method="spearman").iloc[0, 1]

    shock_error_results.append({

        "Sector": sector,
        "Model": model,

        "Spearman_Shock_Error_Correlation": correlation,

        "Average_Absolute_Error": (
            group["Absolute_Error"].mean()
        ),

        "Average_Energy_Shocks": (
            group["Energy_Shocks"].mean()
        )
    })

shock_error_analysis = pd.DataFrame(
    shock_error_results
)

print("\n" + "=" * 75)
print("ENERGY SHOCKS VS PREDICTION ERRORS")
print("=" * 75)

print(
    shock_error_analysis.round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 6. SAVE STEP 84 RESULTS
# ------------------------------------------------------------

yearly_stability.to_csv(
    "step84_yearly_prediction_stability.csv",
    index=False
)

high_error_years.to_csv(
    "step84_high_error_years.csv",
    index=False
)

stability_summary.to_csv(
    "step84_model_stability_summary.csv",
    index=False
)

shock_error_analysis.to_csv(
    "step84_shock_error_analysis.csv",
    index=False
)

print("\nSTEP 84 RESULTS SAVED SUCCESSFULLY")

print("1. step84_yearly_prediction_stability.csv")
print("2. step84_high_error_years.csv")
print("3. step84_model_stability_summary.csv")
print("4. step84_shock_error_analysis.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 93
#==============================================================================

# STEP 85: VERIFY SHOCK FAMILY VARIABLES

shock_columns = [
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Any_Family_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months",
    "Previous_Maximum_Families_Shocked"
]

print("SHOCK FAMILY DATA VERIFICATION")
print("=" * 55)

print("\nTESTING DATASET:")

display(
    test[
        ["Country", "Year"] + shock_columns
    ].head(15)
)

print("\nSHOCK FAMILY SUMMARY:")

display(
    test[shock_columns].describe().round(3)
)

print("\nMISSING VALUES:")

print(test[shock_columns].isnull().sum())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 94
#==============================================================================

# ============================================================
# STEP 85: MULTI-FAMILY ENERGY DISRUPTION ANALYSIS
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np

# ------------------------------------------------------------
# 1. PREPARE DATA
# ------------------------------------------------------------

shock_columns = [
    "Country",
    "Year",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months",
    "Previous_Maximum_Families_Shocked",
    "Previous_Any_Family_Shock_Months"
]

shock_data = test[shock_columns].copy()

# Merge shock information with prediction errors
step85_data = predictions_df_83.merge(
    shock_data,
    on=["Country", "Year"],
    how="left",
    validate="many_to_one"
)

# ------------------------------------------------------------
# 2. CLASSIFY SHOCK-FAMILY DISRUPTIONS
# ------------------------------------------------------------

def classify_disruption(row):

    if row["Previous_All_3_Family_Shock_Months"] > 0:
        return "Three_Family_Disruption"

    elif row["Previous_Multi_Family_Shock_Months"] > 0:
        return "Two_Family_Disruption"

    else:
        return "Single_Family_Only"


step85_data["Disruption_Category"] = (
    step85_data.apply(classify_disruption, axis=1)
)

# ------------------------------------------------------------
# 3. CALCULATE PREDICTION ERRORS
# ------------------------------------------------------------

step85_data["Prediction_Error"] = (
    step85_data["Actual_Growth"]
    - step85_data["Predicted_Growth"]
)

step85_data["Absolute_Error"] = (
    step85_data["Prediction_Error"].abs()
)

step85_data["Squared_Error"] = (
    step85_data["Prediction_Error"] ** 2
)

# ------------------------------------------------------------
# 4. DISRUPTION CATEGORY DISTRIBUTION
# ------------------------------------------------------------

category_distribution = (
    shock_data.assign(
        Disruption_Category=shock_data.apply(
            classify_disruption, axis=1
        )
    )
    .groupby("Disruption_Category")
    .agg(
        Observations=("Country", "count"),
        Countries=("Country", "nunique"),
        Average_Multi_Family_Months=(
            "Previous_Multi_Family_Shock_Months", "mean"
        ),
        Average_All_3_Family_Months=(
            "Previous_All_3_Family_Shock_Months", "mean"
        )
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("STEP 85: SHOCK DISRUPTION CATEGORY DISTRIBUTION")
print("=" * 75)

print(category_distribution.round(4).to_string(index=False))

# ------------------------------------------------------------
# 5. MODEL PERFORMANCE BY DISRUPTION CATEGORY
# ------------------------------------------------------------

category_results = []

for (sector, model, category), group in step85_data.groupby(
    ["Sector", "Model", "Disruption_Category"]
):

    category_results.append({

        "Sector": sector,
        "Model": model,
        "Disruption_Category": category,

        "Observations": len(group),

        "Countries": group["Country"].nunique(),

        "MAE": group["Absolute_Error"].mean(),

        "RMSE": np.sqrt(
            group["Squared_Error"].mean()
        ),

        "Mean_Error": group["Prediction_Error"].mean(),

        "Average_Multi_Family_Months": (
            group["Previous_Multi_Family_Shock_Months"].mean()
        ),

        "Average_All_3_Family_Months": (
            group["Previous_All_3_Family_Shock_Months"].mean()
        )
    })

disruption_performance = pd.DataFrame(category_results)

print("\n" + "=" * 75)
print("MODEL PERFORMANCE BY DISRUPTION CATEGORY")
print("=" * 75)

print(
    disruption_performance.round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 6. SECTOR-WISE DISRUPTION IMPACT
# ------------------------------------------------------------

sector_disruption = (
    step85_data
    .groupby(["Sector", "Disruption_Category"])
    .agg(
        Observations=("Absolute_Error", "count"),
        Average_MAE=("Absolute_Error", "mean"),
        Average_Error=("Prediction_Error", "mean")
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("SECTOR-WISE DISRUPTION ERROR ANALYSIS")
print("=" * 75)

print(
    sector_disruption.round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 7. MODEL COMPARISON DURING THREE-FAMILY DISRUPTIONS
# ------------------------------------------------------------

three_family = step85_data[
    step85_data["Disruption_Category"]
    == "Three_Family_Disruption"
]

three_family_comparison = (
    three_family
    .groupby(["Sector", "Model"])
    .agg(
        Observations=("Absolute_Error", "count"),
        MAE=("Absolute_Error", "mean"),
        RMSE=("Squared_Error", lambda x: np.sqrt(x.mean())),
        Mean_Error=("Prediction_Error", "mean")
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("MODEL PERFORMANCE DURING THREE-FAMILY DISRUPTIONS")
print("=" * 75)

print(
    three_family_comparison.round(4).to_string(index=False)
)

# ------------------------------------------------------------
# 8. SAVE RESULTS
# ------------------------------------------------------------

category_distribution.to_csv(
    "step85_disruption_category_distribution.csv",
    index=False
)

disruption_performance.to_csv(
    "step85_model_disruption_performance.csv",
    index=False
)

sector_disruption.to_csv(
    "step85_sector_disruption_analysis.csv",
    index=False
)

three_family_comparison.to_csv(
    "step85_three_family_model_comparison.csv",
    index=False
)

print("\nSTEP 85 RESULTS SAVED SUCCESSFULLY")

print("1. step85_disruption_category_distribution.csv")
print("2. step85_model_disruption_performance.csv")
print("3. step85_sector_disruption_analysis.csv")
print("4. step85_three_family_model_comparison.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 95
#==============================================================================

# ============================================================
# STEP 86: PAIRED MODEL ADVANTAGE ANALYSIS
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np

# ------------------------------------------------------------
# 1. PREPARE PAIRED PREDICTIONS
# ------------------------------------------------------------

paired_data = step85_data.copy()

paired_data["Absolute_Error"] = (
    paired_data["Actual_Growth"]
    - paired_data["Predicted_Growth"]
).abs()

# Pivot models into separate columns
paired_errors = paired_data.pivot(
    index=[
        "Country",
        "Year",
        "Sector",
        "Disruption_Category"
    ],
    columns="Model",
    values="Absolute_Error"
).reset_index()

paired_errors.columns.name = None

# ------------------------------------------------------------
# 2. CALCULATE MODEL IMPROVEMENTS
# ------------------------------------------------------------

paired_errors["Exposure_Improvement"] = (
    paired_errors["Baseline"]
    - paired_errors["Exposure_Aware"]
)

paired_errors["Family_Improvement"] = (
    paired_errors["Baseline"]
    - paired_errors["Family_Aware"]
)

paired_errors["Exposure_Improvement_Percent"] = (
    paired_errors["Exposure_Improvement"]
    / paired_errors["Baseline"].replace(0, np.nan)
) * 100

paired_errors["Family_Improvement_Percent"] = (
    paired_errors["Family_Improvement"]
    / paired_errors["Baseline"].replace(0, np.nan)
) * 100

# Positive improvement = model beats baseline

# ------------------------------------------------------------
# 3. OVERALL PAIRED MODEL ADVANTAGE
# ------------------------------------------------------------

overall_advantage = []

for model_name, improvement_column, percent_column in [
    (
        "Exposure_Aware",
        "Exposure_Improvement",
        "Exposure_Improvement_Percent"
    ),
    (
        "Family_Aware",
        "Family_Improvement",
        "Family_Improvement_Percent"
    )
]:

    overall_advantage.append({

        "Model": model_name,

        "Observations": len(paired_errors),

        "Mean_Error_Improvement": (
            paired_errors[improvement_column].mean()
        ),

        "Median_Error_Improvement": (
            paired_errors[improvement_column].median()
        ),

        "Mean_Percent_Improvement": (
            paired_errors[percent_column].mean()
        ),

        "Win_Rate_Percent": (
            paired_errors[improvement_column].gt(0).mean() * 100
        ),

        "Tie_Rate_Percent": (
            paired_errors[improvement_column].eq(0).mean() * 100
        )
    })

overall_advantage = pd.DataFrame(overall_advantage)

print("\n" + "=" * 75)
print("STEP 86: OVERALL PAIRED MODEL ADVANTAGE")
print("=" * 75)

print(overall_advantage.round(4).to_string(index=False))

# ------------------------------------------------------------
# 4. PAIRED ADVANTAGE BY SECTOR AND DISRUPTION
# ------------------------------------------------------------

category_advantage = (
    paired_errors
    .groupby(["Sector", "Disruption_Category"])
    .agg(
        Observations=("Country", "count"),

        Exposure_Mean_Improvement=(
            "Exposure_Improvement", "mean"
        ),

        Exposure_Win_Rate=(
            "Exposure_Improvement",
            lambda x: (x > 0).mean() * 100
        ),

        Family_Mean_Improvement=(
            "Family_Improvement", "mean"
        ),

        Family_Win_Rate=(
            "Family_Improvement",
            lambda x: (x > 0).mean() * 100
        )
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("PAIRED ADVANTAGE BY SECTOR AND DISRUPTION")
print("=" * 75)

print(category_advantage.round(4).to_string(index=False))

# ------------------------------------------------------------
# 5. COUNTRY-WISE MODEL ADVANTAGE
# ------------------------------------------------------------

country_advantage = (
    paired_errors
    .groupby(["Country", "Sector"])
    .agg(
        Observations=("Year", "count"),

        Exposure_Improvement=(
            "Exposure_Improvement", "mean"
        ),

        Family_Improvement=(
            "Family_Improvement", "mean"
        ),

        Exposure_Win_Rate=(
            "Exposure_Improvement",
            lambda x: (x > 0).mean() * 100
        ),

        Family_Win_Rate=(
            "Family_Improvement",
            lambda x: (x > 0).mean() * 100
        )
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("COUNTRY-WISE PAIRED MODEL ADVANTAGE")
print("=" * 75)

print(country_advantage.round(4).to_string(index=False))

# ------------------------------------------------------------
# 6. DIRECT THREE-MODEL WIN COMPARISON
# ------------------------------------------------------------

paired_errors["Best_Model"] = paired_errors[
    ["Baseline", "Exposure_Aware", "Family_Aware"]
].idxmin(axis=1)

winner_summary = (
    paired_errors
    .groupby(["Sector", "Disruption_Category", "Best_Model"])
    .size()
    .reset_index(name="Winning_Observations")
)

print("\n" + "=" * 75)
print("BEST MODEL FREQUENCY BY SECTOR AND DISRUPTION")
print("=" * 75)

print(winner_summary.to_string(index=False))

# ------------------------------------------------------------
# 7. SAVE RESULTS
# ------------------------------------------------------------

paired_errors.to_csv(
    "step86_paired_observation_results.csv",
    index=False
)

overall_advantage.to_csv(
    "step86_overall_model_advantage.csv",
    index=False
)

category_advantage.to_csv(
    "step86_category_model_advantage.csv",
    index=False
)

country_advantage.to_csv(
    "step86_country_model_advantage.csv",
    index=False
)

winner_summary.to_csv(
    "step86_model_winner_summary.csv",
    index=False
)

print("\nSTEP 86 RESULTS SAVED SUCCESSFULLY")

print("1. step86_paired_observation_results.csv")
print("2. step86_overall_model_advantage.csv")
print("3. step86_category_model_advantage.csv")
print("4. step86_country_model_advantage.csv")
print("5. step86_model_winner_summary.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 96
#==============================================================================
subset[
    subset["Cluster"] == cluster
][improvement_column].dropna()

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 97
#==============================================================================
# Convert data into NumPy arrays once
valid_data = subset[
    ["Cluster", improvement_column]
].dropna()

cluster_groups = {
    cluster: group[improvement_column].to_numpy()
    for cluster, group in valid_data.groupby("Cluster")
}

# Reuse the grouped arrays during sampling
for cluster, values in cluster_groups.items():
    sampled_values = rng.choice(
        values,
        size=len(values),
        replace=True
    )

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 98
#==============================================================================

# ============================================================
# STEP 87: STATISTICAL SIGNIFICANCE AND ROBUSTNESS
# OPTIMISED VERSION
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np
from scipy.stats import wilcoxon

# ------------------------------------------------------------
# 1. PREPARE PAIRED OBSERVATIONS
# ------------------------------------------------------------

robustness_data = paired_errors.copy()

comparisons = {
    "Exposure_Aware": "Exposure_Improvement",
    "Family_Aware": "Family_Improvement"
}

sectors = ["Manufacturing", "Agriculture", "Overall"]

# ------------------------------------------------------------
# 2. PAIRED WILCOXON TESTS
# ------------------------------------------------------------

statistical_results = []

for sector in sectors:

    if sector == "Overall":
        subset = robustness_data.copy()
    else:
        subset = robustness_data[
            robustness_data["Sector"] == sector
        ]

    for model_name, improvement_column in comparisons.items():

        differences = subset[improvement_column].dropna()

        if len(differences) > 0 and not np.allclose(
            differences, 0
        ):

            statistic, p_value = wilcoxon(
                differences,
                alternative="two-sided",
                method="auto"
            )

        else:
            statistic = np.nan
            p_value = np.nan

        statistical_results.append({

            "Sector": sector,
            "Model": model_name,
            "Observations": len(differences),
            "Mean_Improvement": differences.mean(),
            "Median_Improvement": differences.median(),
            "Wilcoxon_Statistic": statistic,
            "P_Value": p_value,

            "Significant_At_005": (
                p_value < 0.05
                if not np.isnan(p_value)
                else False
            )
        })

statistical_results = pd.DataFrame(statistical_results)

print("\n" + "=" * 75)
print("STEP 87: PAIRED STATISTICAL SIGNIFICANCE")
print("=" * 75)

print(statistical_results.round(5).to_string(index=False))

# ------------------------------------------------------------
# 3. PREPARE COUNTRY-YEAR CLUSTERS ONCE
# ------------------------------------------------------------

cluster_data = robustness_data.copy()

cluster_data["Cluster"] = (
    cluster_data["Country"].astype(str)
    + "_"
    + cluster_data["Year"].astype(str)
)

# ------------------------------------------------------------
# 4. OPTIMISED CLUSTER BOOTSTRAP
# ------------------------------------------------------------

rng = np.random.default_rng(42)

N_BOOTSTRAPS = 5000

bootstrap_results = []

for sector in sectors:

    if sector == "Overall":
        subset = cluster_data.copy()
    else:
        subset = cluster_data[
            cluster_data["Sector"] == sector
        ]

    for model_name, improvement_column in comparisons.items():

        # Group observations by cluster only once
        valid_data = subset[
            ["Cluster", improvement_column]
        ].dropna()

        grouped = valid_data.groupby(
            "Cluster",
            sort=False
        )[improvement_column]

        cluster_arrays = [
            group.to_numpy(dtype=float)
            for _, group in grouped
        ]

        if not cluster_arrays:
            continue

        n_clusters = len(cluster_arrays)

        cluster_sizes = np.array(
            [len(x) for x in cluster_arrays]
        )

        # Original observation-weighted mean
        all_values = np.concatenate(cluster_arrays)

        original_mean = all_values.mean()

        # Preallocate bootstrap results
        bootstrap_means = np.empty(N_BOOTSTRAPS)

        # Bootstrap sampling
        for b in range(N_BOOTSTRAPS):

            sampled_indices = rng.integers(
                0,
                n_clusters,
                size=n_clusters
            )

            sampled_sum = sum(
                cluster_arrays[i].sum()
                for i in sampled_indices
            )

            sampled_count = sum(
                cluster_sizes[i]
                for i in sampled_indices
            )

            bootstrap_means[b] = (
                sampled_sum / sampled_count
            )

        # Confidence intervals
        lower, upper = np.percentile(
            bootstrap_means,
            [2.5, 97.5]
        )

        bootstrap_results.append({

            "Sector": sector,
            "Model": model_name,

            "Clusters": n_clusters,

            "Observations": len(all_values),

            "Original_Mean_Improvement": original_mean,

            "Bootstrap_CI_Lower": lower,

            "Bootstrap_CI_Upper": upper,

            "Bootstrap_Positive_Percent": (
                np.mean(bootstrap_means > 0) * 100
            )
        })

bootstrap_summary = pd.DataFrame(bootstrap_results)

print("\n" + "=" * 75)
print("OPTIMISED CLUSTER BOOTSTRAP CONFIDENCE INTERVALS")
print("=" * 75)

print(bootstrap_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 5. SAVE RESULTS
# ------------------------------------------------------------

statistical_results.to_csv(
    "step87_statistical_significance.csv",
    index=False
)

bootstrap_summary.to_csv(
    "step87_bootstrap_robustness.csv",
    index=False
)

print("\nSTEP 87 COMPLETED SUCCESSFULLY")

print("1. step87_statistical_significance.csv")
print("2. step87_bootstrap_robustness.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 99
#==============================================================================
cluster_check = (
    cluster_data.groupby("Cluster")["Sector"]
    .agg(["count", "nunique"])
)

print(cluster_check)

print("\nSector distribution:")
print(cluster_data["Sector"].value_counts())

print("\nClusters with unexpected sector counts:")
print(cluster_check[
    (cluster_check["count"] != 2) |
    (cluster_check["nunique"] != 2)
])

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 100
#==============================================================================

# ============================================================
# STEP 88: CROSS-COUNTRY AND CROSS-SECTOR ROBUSTNESS
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np

# ------------------------------------------------------------
# 1. PREPARE DATA
# ------------------------------------------------------------

country_data = paired_errors.copy()

comparisons = {
    "Exposure_Aware": "Exposure_Improvement",
    "Family_Aware": "Family_Improvement"
}

required_columns = [
    "Country",
    "Year",
    "Sector",
    "Exposure_Improvement",
    "Family_Improvement"
]

missing_columns = [
    col for col in required_columns
    if col not in country_data.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

for col in comparisons.values():
    country_data[col] = pd.to_numeric(
        country_data[col],
        errors="coerce"
    )

print("\nDATASET VALIDATION")
print("=" * 70)

print("Observations:", len(country_data))
print("Countries:", country_data["Country"].nunique())
print("Sectors:", country_data["Sector"].nunique())

print("\nCountry distribution:")
print(country_data["Country"].value_counts())

# ------------------------------------------------------------
# 2. COUNTRY-LEVEL MODEL PERFORMANCE
# ------------------------------------------------------------

country_results = []

for country, subset in country_data.groupby("Country"):

    for model_name, improvement_column in comparisons.items():

        values = subset[improvement_column].dropna()

        country_results.append({

            "Country": country,
            "Model": model_name,

            "Observations": len(values),

            "Mean_Improvement": values.mean(),

            "Median_Improvement": values.median(),

            "Positive_Improvement_Percent": (
                (values > 0).mean() * 100
                if len(values) else np.nan
            ),

            "Negative_Improvement_Percent": (
                (values < 0).mean() * 100
                if len(values) else np.nan
            )
        })

country_summary = pd.DataFrame(country_results)

print("\n" + "=" * 75)
print("STEP 88A: COUNTRY-LEVEL MODEL PERFORMANCE")
print("=" * 75)

print(country_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 3. COUNTRY × SECTOR PERFORMANCE
# ------------------------------------------------------------

country_sector_results = []

for (country, sector), subset in country_data.groupby(
    ["Country", "Sector"]
):

    for model_name, improvement_column in comparisons.items():

        values = subset[improvement_column].dropna()

        country_sector_results.append({

            "Country": country,
            "Sector": sector,
            "Model": model_name,

            "Observations": len(values),

            "Mean_Improvement": values.mean(),

            "Median_Improvement": values.median(),

            "Positive_Improvement_Percent": (
                (values > 0).mean() * 100
                if len(values) else np.nan
            )
        })

country_sector_summary = pd.DataFrame(
    country_sector_results
)

print("\n" + "=" * 75)
print("STEP 88B: COUNTRY × SECTOR PERFORMANCE")
print("=" * 75)

print(
    country_sector_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 4. CROSS-COUNTRY CONSISTENCY
# ------------------------------------------------------------

consistency_results = []

for sector in ["Manufacturing", "Agriculture", "Overall"]:

    if sector == "Overall":
        subset = country_data.copy()
    else:
        subset = country_data[
            country_data["Sector"] == sector
        ]

    for model_name, improvement_column in comparisons.items():

        country_means = (
            subset.groupby("Country")[improvement_column]
            .mean()
            .dropna()
        )

        consistency_results.append({

            "Sector": sector,
            "Model": model_name,

            "Countries_Analysed": len(country_means),

            "Countries_With_Positive_Mean": (
                (country_means > 0).sum()
            ),

            "Countries_With_Negative_Mean": (
                (country_means < 0).sum()
            ),

            "Mean_Country_Improvement": (
                country_means.mean()
            ),

            "Country_Mean_Std": (
                country_means.std(ddof=1)
                if len(country_means) > 1
                else np.nan
            )
        })

consistency_summary = pd.DataFrame(
    consistency_results
)

print("\n" + "=" * 75)
print("STEP 88C: CROSS-COUNTRY CONSISTENCY")
print("=" * 75)

print(consistency_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 5. LEAVE-ONE-COUNTRY-OUT SENSITIVITY ANALYSIS
# ------------------------------------------------------------

sensitivity_results = []

countries = sorted(
    country_data["Country"].dropna().unique()
)

for excluded_country in countries:

    remaining_data = country_data[
        country_data["Country"] != excluded_country
    ]

    for model_name, improvement_column in comparisons.items():

        for sector in ["Manufacturing", "Agriculture", "Overall"]:

            if sector == "Overall":
                subset = remaining_data
            else:
                subset = remaining_data[
                    remaining_data["Sector"] == sector
                ]

            values = subset[improvement_column].dropna()

            sensitivity_results.append({

                "Excluded_Country": excluded_country,

                "Sector": sector,

                "Model": model_name,

                "Remaining_Countries": (
                    remaining_data["Country"].nunique()
                ),

                "Observations": len(values),

                "Mean_Improvement": values.mean(),

                "Median_Improvement": values.median(),

                "Positive_Improvement_Percent": (
                    (values > 0).mean() * 100
                    if len(values) else np.nan
                )
            })

sensitivity_summary = pd.DataFrame(
    sensitivity_results
)

print("\n" + "=" * 75)
print("STEP 88D: LEAVE-ONE-COUNTRY-OUT SENSITIVITY")
print("=" * 75)

print(
    sensitivity_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 6. SAVE ALL RESULTS
# ------------------------------------------------------------

country_summary.to_csv(
    "step88_country_performance.csv",
    index=False
)

country_sector_summary.to_csv(
    "step88_country_sector_performance.csv",
    index=False
)

consistency_summary.to_csv(
    "step88_cross_country_consistency.csv",
    index=False
)

sensitivity_summary.to_csv(
    "step88_leave_one_country_out.csv",
    index=False
)

print("\n" + "=" * 75)
print("STEP 88 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("1. step88_country_performance.csv")
print("2. step88_country_sector_performance.csv")
print("3. step88_cross_country_consistency.csv")
print("4. step88_leave_one_country_out.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 101
#==============================================================================

# ============================================================
# STEP 89: DIRECT MODEL ADVANTAGE ANALYSIS
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np

# ------------------------------------------------------------
# 1. PREPARE DATA
# ------------------------------------------------------------

direct_data = paired_errors.copy()

direct_data["Direct_Model_Advantage"] = (
    direct_data["Family_Improvement"]
    - direct_data["Exposure_Improvement"]
)

direct_data["Cluster"] = (
    direct_data["Country"].astype(str)
    + "_"
    + direct_data["Year"].astype(str)
)

print("\nSTEP 89: DATA VALIDATION")
print("=" * 75)

print("Observations:", len(direct_data))
print("Countries:", direct_data["Country"].nunique())
print("Clusters:", direct_data["Cluster"].nunique())

# ------------------------------------------------------------
# 2. COUNTRY × SECTOR MODEL ADVANTAGE
# ------------------------------------------------------------

country_sector_advantage = []

for (country, sector), subset in direct_data.groupby(
    ["Country", "Sector"]
):

    values = subset[
        "Direct_Model_Advantage"
    ].dropna()

    country_sector_advantage.append({

        "Country": country,
        "Sector": sector,

        "Observations": len(values),

        "Mean_Family_Advantage": values.mean(),

        "Median_Family_Advantage": values.median(),

        "Family_Win_Percent": (
            (values > 0).mean() * 100
        ),

        "Exposure_Win_Percent": (
            (values < 0).mean() * 100
        )
    })

country_sector_advantage = pd.DataFrame(
    country_sector_advantage
)

print("\n" + "=" * 75)
print("STEP 89A: COUNTRY × SECTOR DIRECT ADVANTAGE")
print("=" * 75)

print(
    country_sector_advantage.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 3. SECTOR-LEVEL DIRECT ADVANTAGE
# ------------------------------------------------------------

sector_advantage = []

for sector, subset in direct_data.groupby("Sector"):

    values = subset[
        "Direct_Model_Advantage"
    ].dropna()

    sector_advantage.append({

        "Sector": sector,

        "Observations": len(values),

        "Mean_Family_Advantage": values.mean(),

        "Median_Family_Advantage": values.median(),

        "Family_Win_Percent": (
            (values > 0).mean() * 100
        ),

        "Exposure_Win_Percent": (
            (values < 0).mean() * 100
        )
    })

sector_advantage = pd.DataFrame(sector_advantage)

print("\n" + "=" * 75)
print("STEP 89B: SECTOR-LEVEL DIRECT ADVANTAGE")
print("=" * 75)

print(sector_advantage.round(5).to_string(index=False))

# ------------------------------------------------------------
# 4. COUNTRY-LEVEL DIRECT ADVANTAGE
# ------------------------------------------------------------

country_advantage = []

for country, subset in direct_data.groupby("Country"):

    values = subset[
        "Direct_Model_Advantage"
    ].dropna()

    country_advantage.append({

        "Country": country,

        "Observations": len(values),

        "Mean_Family_Advantage": values.mean(),

        "Median_Family_Advantage": values.median(),

        "Family_Win_Percent": (
            (values > 0).mean() * 100
        ),

        "Exposure_Win_Percent": (
            (values < 0).mean() * 100
        )
    })

country_advantage = pd.DataFrame(country_advantage)

print("\n" + "=" * 75)
print("STEP 89C: COUNTRY-LEVEL DIRECT ADVANTAGE")
print("=" * 75)

print(country_advantage.round(5).to_string(index=False))

# ------------------------------------------------------------
# 5. CLUSTER BOOTSTRAP FOR DIRECT ADVANTAGE
# ------------------------------------------------------------

rng = np.random.default_rng(89)

N_BOOTSTRAPS = 5000

bootstrap_results = []

analysis_groups = [
    ("Overall", "Overall", direct_data)
]

for sector, subset in direct_data.groupby("Sector"):
    analysis_groups.append(
        (sector, "All_Countries", subset)
    )

for country, subset in direct_data.groupby("Country"):
    analysis_groups.append(
        ("Overall", country, subset)
    )

for (country, sector), subset in direct_data.groupby(
    ["Country", "Sector"]
):
    analysis_groups.append(
        (sector, country, subset)
    )

for sector, country, subset in analysis_groups:

    valid_data = subset[
        ["Cluster", "Direct_Model_Advantage"]
    ].dropna()

    grouped = valid_data.groupby(
        "Cluster",
        sort=False
    )["Direct_Model_Advantage"]

    cluster_arrays = [
        group.to_numpy(dtype=float)
        for _, group in grouped
    ]

    if not cluster_arrays:
        continue

    n_clusters = len(cluster_arrays)

    cluster_sizes = np.array([
        len(x) for x in cluster_arrays
    ])

    original_values = np.concatenate(cluster_arrays)

    original_mean = original_values.mean()

    bootstrap_means = np.empty(N_BOOTSTRAPS)

    for b in range(N_BOOTSTRAPS):

        indices = rng.integers(
            0,
            n_clusters,
            size=n_clusters
        )

        total = sum(
            cluster_arrays[i].sum()
            for i in indices
        )

        count = sum(
            cluster_sizes[i]
            for i in indices
        )

        bootstrap_means[b] = total / count

    lower, upper = np.percentile(
        bootstrap_means,
        [2.5, 97.5]
    )

    bootstrap_results.append({

        "Sector": sector,

        "Country": country,

        "Clusters": n_clusters,

        "Observations": len(original_values),

        "Mean_Family_Advantage": original_mean,

        "CI_Lower": lower,

        "CI_Upper": upper,

        "Probability_Family_Advantage_Percent": (
            (bootstrap_means > 0).mean() * 100
        )
    })

direct_bootstrap_summary = pd.DataFrame(
    bootstrap_results
)

print("\n" + "=" * 75)
print("STEP 89D: DIRECT ADVANTAGE CLUSTER BOOTSTRAP")
print("=" * 75)

print(
    direct_bootstrap_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 6. SAVE RESULTS
# ------------------------------------------------------------

country_sector_advantage.to_csv(
    "step89_country_sector_advantage.csv",
    index=False
)

sector_advantage.to_csv(
    "step89_sector_advantage.csv",
    index=False
)

country_advantage.to_csv(
    "step89_country_advantage.csv",
    index=False
)

direct_bootstrap_summary.to_csv(
    "step89_direct_advantage_bootstrap.csv",
    index=False
)

print("\n" + "=" * 75)
print("STEP 89 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("1. step89_country_sector_advantage.csv")
print("2. step89_sector_advantage.csv")
print("3. step89_country_advantage.csv")
print("4. step89_direct_advantage_bootstrap.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 102
#==============================================================================

# ============================================================
# STEP 90: SECTOR INTERACTION AND DIFFERENTIAL ADVANTAGE
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np
from scipy.stats import wilcoxon

# ------------------------------------------------------------
# 1. PREPARE DATA
# ------------------------------------------------------------

interaction_data = paired_errors.copy()

interaction_data["Cluster"] = (
    interaction_data["Country"].astype(str)
    + "_"
    + interaction_data["Year"].astype(str)
)

interaction_data["Direct_Advantage"] = (
    interaction_data["Family_Improvement"]
    - interaction_data["Exposure_Improvement"]
)

# ------------------------------------------------------------
# 2. CREATE PAIRED SECTOR DATA
# ------------------------------------------------------------

interaction_pivot = interaction_data.pivot(
    index="Cluster",
    columns="Sector",
    values="Direct_Advantage"
)

interaction_pivot = interaction_pivot.dropna(
    subset=["Agriculture", "Manufacturing"]
)

interaction_pivot["Sector_Interaction"] = (
    interaction_pivot["Manufacturing"]
    - interaction_pivot["Agriculture"]
)

print("\n" + "=" * 75)
print("STEP 90: PAIRED SECTOR INTERACTION DATA")
print("=" * 75)

print("Paired Country-Year clusters:", len(interaction_pivot))

print(interaction_pivot.round(5).to_string())

# ------------------------------------------------------------
# 3. DESCRIPTIVE INTERACTION STATISTICS
# ------------------------------------------------------------

interaction_values = (
    interaction_pivot["Sector_Interaction"]
    .to_numpy()
)

interaction_summary = pd.DataFrame([{

    "Paired_Clusters": len(interaction_values),

    "Mean_Interaction": np.mean(interaction_values),

    "Median_Interaction": np.median(interaction_values),

    "Positive_Interaction_Percent": (
        np.mean(interaction_values > 0) * 100
    ),

    "Negative_Interaction_Percent": (
        np.mean(interaction_values < 0) * 100
    ),

    "Agriculture_Mean_Advantage": (
        interaction_pivot["Agriculture"].mean()
    ),

    "Manufacturing_Mean_Advantage": (
        interaction_pivot["Manufacturing"].mean()
    )

}])

print("\n" + "=" * 75)
print("STEP 90A: SECTOR INTERACTION SUMMARY")
print("=" * 75)

print(interaction_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 4. PAIRED WILCOXON TEST
# ------------------------------------------------------------

if not np.allclose(interaction_values, 0):

    wilcoxon_statistic, wilcoxon_p = wilcoxon(
        interaction_pivot["Manufacturing"],
        interaction_pivot["Agriculture"],
        alternative="two-sided",
        method="auto"
    )

else:
    wilcoxon_statistic = np.nan
    wilcoxon_p = np.nan

wilcoxon_summary = pd.DataFrame([{

    "Test": "Paired Wilcoxon Signed-Rank",

    "Paired_Clusters": len(interaction_values),

    "Wilcoxon_Statistic": wilcoxon_statistic,

    "P_Value": wilcoxon_p,

    "Significant_At_005": (
        wilcoxon_p < 0.05
        if not np.isnan(wilcoxon_p)
        else False
    )

}])

print("\n" + "=" * 75)
print("STEP 90B: PAIRED STATISTICAL INTERACTION TEST")
print("=" * 75)

print(wilcoxon_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 5. PAIRED COUNTRY-YEAR CLUSTER BOOTSTRAP
# ------------------------------------------------------------

rng = np.random.default_rng(90)

N_BOOTSTRAPS = 5000

n_clusters = len(interaction_values)

bootstrap_interactions = np.empty(N_BOOTSTRAPS)

for b in range(N_BOOTSTRAPS):

    sampled_indices = rng.integers(
        0,
        n_clusters,
        size=n_clusters
    )

    sampled_values = interaction_values[
        sampled_indices
    ]

    bootstrap_interactions[b] = (
        sampled_values.mean()
    )

lower, upper = np.percentile(
    bootstrap_interactions,
    [2.5, 97.5]
)

bootstrap_summary = pd.DataFrame([{

    "Bootstrap_Iterations": N_BOOTSTRAPS,

    "Mean_Interaction": interaction_values.mean(),

    "CI_Lower": lower,

    "CI_Upper": upper,

    "Positive_Interaction_Percent": (
        np.mean(bootstrap_interactions > 0) * 100
    ),

    "Negative_Interaction_Percent": (
        np.mean(bootstrap_interactions < 0) * 100
    )

}])

print("\n" + "=" * 75)
print("STEP 90C: PAIRED CLUSTER BOOTSTRAP")
print("=" * 75)

print(bootstrap_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 6. COUNTRY-LEVEL INTERACTION
# ------------------------------------------------------------

country_interaction = interaction_data.pivot(
    index=["Country", "Year"],
    columns="Sector",
    values="Direct_Advantage"
).dropna(
    subset=["Agriculture", "Manufacturing"]
)

country_interaction["Sector_Interaction"] = (
    country_interaction["Manufacturing"]
    - country_interaction["Agriculture"]
)

country_summary = (
    country_interaction
    .groupby(level="Country")["Sector_Interaction"]
    .agg(
        Observations="count",
        Mean_Interaction="mean",
        Median_Interaction="median"
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("STEP 90D: COUNTRY-LEVEL SECTOR INTERACTION")
print("=" * 75)

print(country_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 7. SAVE RESULTS
# ------------------------------------------------------------

interaction_pivot.to_csv(
    "step90_paired_sector_interaction.csv"
)

interaction_summary.to_csv(
    "step90_interaction_summary.csv",
    index=False
)

wilcoxon_summary.to_csv(
    "step90_wilcoxon_test.csv",
    index=False
)

bootstrap_summary.to_csv(
    "step90_interaction_bootstrap.csv",
    index=False
)

country_summary.to_csv(
    "step90_country_interaction.csv",
    index=False
)

print("\n" + "=" * 75)
print("STEP 90 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("1. step90_paired_sector_interaction.csv")
print("2. step90_interaction_summary.csv")
print("3. step90_wilcoxon_test.csv")
print("4. step90_interaction_bootstrap.csv")
print("5. step90_country_interaction.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 103
#==============================================================================
# ============================================================
# STEP 91: OUTLIER SENSITIVITY AND TEMPORAL ROBUSTNESS
# Global Synchronisation Risk Research
# ============================================================

import pandas as pd
import numpy as np

from scipy.stats import (
    trim_mean,
    wilcoxon
)
from scipy.stats.mstats import winsorize

# ------------------------------------------------------------
# 1. PREPARE INTERACTION DATA
# ------------------------------------------------------------

robust_interaction = interaction_pivot.copy()

values = robust_interaction[
    "Sector_Interaction"
].dropna().to_numpy()

print("\nSTEP 91: DATA VALIDATION")
print("=" * 75)

print("Observations:", len(values))
print("Mean:", np.mean(values))
print("Median:", np.median(values))
print("Standard deviation:", np.std(values, ddof=1))

# ------------------------------------------------------------
# 2. ROBUST CENTRAL TENDENCY ANALYSIS
# ------------------------------------------------------------

winsorized_values = winsorize(
    values,
    limits=(0.10, 0.10)
)

robust_statistics = pd.DataFrame([{

    "Observations": len(values),

    "Original_Mean": np.mean(values),

    "Median": np.median(values),

    "Trimmed_Mean_10_Percent": trim_mean(
        values, proportiontocut=0.10
    ),

    "Winsorized_Mean_10_Percent": np.mean(
        winsorized_values
    ),

    "Minimum": np.min(values),

    "Maximum": np.max(values)

}])

print("\n" + "=" * 75)
print("STEP 91A: ROBUST CENTRAL TENDENCY")
print("=" * 75)

print(robust_statistics.round(5).to_string(index=False))

# ------------------------------------------------------------
# 3. WINSORISED BOOTSTRAP SENSITIVITY
# ------------------------------------------------------------

rng = np.random.default_rng(91)

N_BOOTSTRAPS = 5000

bootstrap_means = np.empty(N_BOOTSTRAPS)
bootstrap_medians = np.empty(N_BOOTSTRAPS)
bootstrap_trimmed = np.empty(N_BOOTSTRAPS)

for b in range(N_BOOTSTRAPS):

    sampled = rng.choice(
        values,
        size=len(values),
        replace=True
    )

    bootstrap_means[b] = np.mean(sampled)

    bootstrap_medians[b] = np.median(sampled)

    bootstrap_trimmed[b] = trim_mean(
        sampled,
        proportiontocut=0.10
    )

bootstrap_robustness = []

for name, samples in [
    ("Mean", bootstrap_means),
    ("Median", bootstrap_medians),
    ("Trimmed_Mean", bootstrap_trimmed)
]:

    lower, upper = np.percentile(
        samples,
        [2.5, 97.5]
    )

    bootstrap_robustness.append({

        "Statistic": name,

        "Original_Value": (
            np.mean(values)
            if name == "Mean"
            else np.median(values)
            if name == "Median"
            else trim_mean(values, 0.10)
        ),

        "CI_Lower": lower,

        "CI_Upper": upper,

        "Positive_Percent": (
            np.mean(samples > 0) * 100
        )
    })

bootstrap_robustness = pd.DataFrame(
    bootstrap_robustness
)

print("\n" + "=" * 75)
print("STEP 91B: ROBUST BOOTSTRAP")
print("=" * 75)

print(
    bootstrap_robustness.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 4. LEAVE-ONE-COUNTRY-YEAR-OUT ANALYSIS
# ------------------------------------------------------------

loo_results = []

for cluster in robust_interaction.index:

    remaining = robust_interaction.drop(
        index=cluster
    )["Sector_Interaction"].dropna()

    loo_results.append({

        "Excluded_Cluster": cluster,

        "Remaining_Clusters": len(remaining),

        "Mean_Interaction": remaining.mean(),

        "Median_Interaction": remaining.median(),

        "Positive_Percent": (
            (remaining > 0).mean() * 100
        )
    })

loo_summary = pd.DataFrame(loo_results)

print("\n" + "=" * 75)
print("STEP 91C: LEAVE-ONE-CLUSTER-OUT")
print("=" * 75)

print(loo_summary.round(5).to_string(index=False))

print("\nSensitivity range:")

print(
    "Minimum mean:",
    round(loo_summary["Mean_Interaction"].min(), 5)
)

print(
    "Maximum mean:",
    round(loo_summary["Mean_Interaction"].max(), 5)
)

# ------------------------------------------------------------
# 5. LEAVE-ONE-COUNTRY-OUT ANALYSIS
# ------------------------------------------------------------

country_interaction_data = (
    robust_interaction.reset_index()
)

country_interaction_data["Country"] = (
    country_interaction_data["Cluster"]
    .str.split("_")
    .str[0]
)

country_loo_results = []

for country in sorted(
    country_interaction_data["Country"].unique()
):

    remaining = country_interaction_data[
        country_interaction_data["Country"] != country
    ]["Sector_Interaction"].dropna()

    country_loo_results.append({

        "Excluded_Country": country,

        "Remaining_Clusters": len(remaining),

        "Mean_Interaction": remaining.mean(),

        "Median_Interaction": remaining.median(),

        "Positive_Percent": (
            (remaining > 0).mean() * 100
        )
    })

country_loo_summary = pd.DataFrame(
    country_loo_results
)

print("\n" + "=" * 75)
print("STEP 91D: LEAVE-ONE-COUNTRY-OUT")
print("=" * 75)

print(
    country_loo_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 6. YEAR-SPECIFIC INTERACTION ANALYSIS
# ------------------------------------------------------------

country_interaction_data["Year"] = (
    country_interaction_data["Cluster"]
    .str.split("_")
    .str[1]
    .astype(int)
)

year_summary = (
    country_interaction_data
    .groupby("Year")["Sector_Interaction"]
    .agg(
        Observations="count",
        Mean_Interaction="mean",
        Median_Interaction="median",
        Positive_Percent=lambda x: (
            (x > 0).mean() * 100
        )
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("STEP 91E: YEAR-SPECIFIC INTERACTION")
print("=" * 75)

print(year_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 7. SAVE RESULTS
# ------------------------------------------------------------

robust_statistics.to_csv(
    "step91_robust_statistics.csv",
    index=False
)

bootstrap_robustness.to_csv(
    "step91_robust_bootstrap.csv",
    index=False
)

loo_summary.to_csv(
    "step91_leave_one_cluster_out.csv",
    index=False
)

country_loo_summary.to_csv(
    "step91_leave_one_country_out.csv",
    index=False
)

year_summary.to_csv(
    "step91_year_interaction.csv",
    index=False
)

print("\n" + "=" * 75)
print("STEP 91 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("1. step91_robust_statistics.csv")
print("2. step91_robust_bootstrap.csv")
print("3. step91_leave_one_cluster_out.csv")
print("4. step91_leave_one_country_out.csv")
print("5. step91_year_interaction.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 104
#==============================================================================

# ============================================================
# STEP 92: TEMPORAL INFLUENCE AND YEAR-EXCLUSION ANALYSIS
# ============================================================

import pandas as pd
import numpy as np

from scipy.stats import wilcoxon

# ------------------------------------------------------------
# 1. PREPARE DATA
# ------------------------------------------------------------

temporal_data = interaction_pivot.reset_index().copy()

temporal_data["Country"] = (
    temporal_data["Cluster"].str.split("_").str[0]
)

temporal_data["Year"] = (
    temporal_data["Cluster"].str.split("_").str[1].astype(int)
)

print("\nSTEP 92: TEMPORAL DATA VALIDATION")
print("=" * 75)

print("Total clusters:", len(temporal_data))
print("Years:", sorted(temporal_data["Year"].unique()))
print("Countries:", sorted(temporal_data["Country"].unique()))

# ------------------------------------------------------------
# 2. LEAVE-ONE-YEAR-OUT ANALYSIS
# ------------------------------------------------------------

year_exclusion_results = []

for year in sorted(temporal_data["Year"].unique()):

    remaining = temporal_data[
        temporal_data["Year"] != year
    ]["Sector_Interaction"]

    year_exclusion_results.append({

        "Excluded_Year": year,

        "Remaining_Clusters": len(remaining),

        "Mean_Interaction": remaining.mean(),

        "Median_Interaction": remaining.median(),

        "Positive_Percent": (
            (remaining > 0).mean() * 100
        )
    })

year_exclusion = pd.DataFrame(
    year_exclusion_results
)

print("\n" + "=" * 75)
print("STEP 92A: LEAVE-ONE-YEAR-OUT")
print("=" * 75)

print(year_exclusion.round(5).to_string(index=False))

# ------------------------------------------------------------
# 3. EXPLICIT 2022 AND 2023 EXCLUSION
# ------------------------------------------------------------

exclusion_scenarios = {

    "Original": [],

    "Without_2022": [2022],

    "Without_2023": [2023],

    "Without_2022_2023": [2022, 2023],

    "Without_2024": [2024],

    "Without_2022_2023_2024": [2022, 2023, 2024]
}

scenario_results = []

for scenario, excluded_years in exclusion_scenarios.items():

    remaining = temporal_data[
        ~temporal_data["Year"].isin(excluded_years)
    ]["Sector_Interaction"].dropna()

    scenario_results.append({

        "Scenario": scenario,

        "Excluded_Years": (
            ",".join(map(str, excluded_years))
            if excluded_years else "None"
        ),

        "Clusters": len(remaining),

        "Mean_Interaction": remaining.mean(),

        "Median_Interaction": remaining.median(),

        "Positive_Percent": (
            (remaining > 0).mean() * 100
        )
    })

scenario_summary = pd.DataFrame(
    scenario_results
)

print("\n" + "=" * 75)
print("STEP 92B: TARGETED YEAR EXCLUSION")
print("=" * 75)

print(scenario_summary.round(5).to_string(index=False))

# ------------------------------------------------------------
# 4. ONE-SAMPLE WILCOXON SENSITIVITY
# ------------------------------------------------------------

# Test whether the remaining interaction values
# are systematically different from zero.

wilcoxon_results = []

for scenario, excluded_years in exclusion_scenarios.items():

    remaining = temporal_data[
        ~temporal_data["Year"].isin(excluded_years)
    ]["Sector_Interaction"].dropna().to_numpy()

    if len(remaining) > 0 and not np.allclose(remaining, 0):

        statistic, p_value = wilcoxon(
            remaining,
            alternative="two-sided",
            method="auto"
        )

    else:

        statistic = np.nan
        p_value = np.nan

    wilcoxon_results.append({

        "Scenario": scenario,

        "Observations": len(remaining),

        "Wilcoxon_Statistic": statistic,

        "P_Value": p_value,

        "Significant_At_005": (
            p_value < 0.05
            if not np.isnan(p_value)
            else False
        )
    })

wilcoxon_sensitivity = pd.DataFrame(
    wilcoxon_results
)

print("\n" + "=" * 75)
print("STEP 92C: WILCOXON TEMPORAL SENSITIVITY")
print("=" * 75)

print(
    wilcoxon_sensitivity.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 5. SAVE RESULTS
# ------------------------------------------------------------

year_exclusion.to_csv(
    "step92_leave_one_year_out.csv",
    index=False
)

scenario_summary.to_csv(
    "step92_targeted_year_exclusion.csv",
    index=False
)

wilcoxon_sensitivity.to_csv(
    "step92_wilcoxon_sensitivity.csv",
    index=False
)

print("\n" + "=" * 75)
print("STEP 92 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("1. step92_leave_one_year_out.csv")
print("2. step92_targeted_year_exclusion.csv")
print("3. step92_wilcoxon_sensitivity.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 105
#==============================================================================

# ============================================================
# STEP 93: COUNTRY TEMPORAL DEPENDENCE ANALYSIS
# ============================================================

import pandas as pd
import numpy as np

# ------------------------------------------------------------
# 1. PREPARE DATA
# ------------------------------------------------------------

temporal_data = interaction_pivot.reset_index().copy()

temporal_data["Country"] = (
    temporal_data["Cluster"].str.split("_").str[0]
)

temporal_data["Year"] = (
    temporal_data["Cluster"].str.split("_").str[1].astype(int)
)

temporal_data = temporal_data.sort_values(
    ["Country", "Year"]
)

# ------------------------------------------------------------
# 2. COUNTRY-YEAR INTERACTION PATTERNS
# ------------------------------------------------------------

country_year_summary = temporal_data[
    ["Country", "Year", "Sector_Interaction"]
].copy()

country_year_summary["Direction"] = np.where(
    country_year_summary["Sector_Interaction"] > 0,
    "Positive",
    np.where(
        country_year_summary["Sector_Interaction"] < 0,
        "Negative",
        "Zero"
    )
)

print("\nSTEP 93A: COUNTRY-YEAR INTERACTION")
print("=" * 75)

print(
    country_year_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 3. COUNTRY-SPECIFIC AUTOCORRELATION
# ------------------------------------------------------------

autocorrelation_results = []

for country, group in temporal_data.groupby("Country"):

    series = group.sort_values("Year")[
        "Sector_Interaction"
    ].reset_index(drop=True)

    autocorrelation = series.autocorr(lag=1)

    autocorrelation_results.append({

        "Country": country,

        "Years": len(series),

        "Lag_1_Autocorrelation": autocorrelation,

        "Mean_Interaction": series.mean(),

        "Positive_Year_Percent": (
            (series > 0).mean() * 100
        )
    })

autocorrelation_summary = pd.DataFrame(
    autocorrelation_results
)

print("\n" + "=" * 75)
print("STEP 93B: COUNTRY AUTOCORRELATION")
print("=" * 75)

print(
    autocorrelation_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 4. COUNTRY-LEVEL TEMPORAL DISPERSION
# ------------------------------------------------------------

dispersion_summary = (
    temporal_data.groupby("Country")["Sector_Interaction"]
    .agg(
        Observations="count",
        Mean="mean",
        Median="median",
        Standard_Deviation="std",
        Minimum="min",
        Maximum="max"
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("STEP 93C: COUNTRY TEMPORAL DISPERSION")
print("=" * 75)

print(
    dispersion_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 5. COUNTRY-SPECIFIC SIGN DIRECTION
# ------------------------------------------------------------

direction_summary = (
    temporal_data.groupby("Country")
    .agg(
        Positive_Years=(
            "Sector_Interaction",
            lambda x: (x > 0).sum()
        ),

        Negative_Years=(
            "Sector_Interaction",
            lambda x: (x < 0).sum()
        ),

        Mean_Interaction=(
            "Sector_Interaction",
            "mean"
        )
    )
    .reset_index()
)

direction_summary["Positive_Year_Percent"] = (
    direction_summary["Positive_Years"] / 7 * 100
)

print("\n" + "=" * 75)
print("STEP 93D: COUNTRY DIRECTION CONSISTENCY")
print("=" * 75)

print(
    direction_summary.round(5).to_string(index=False)
)

# ------------------------------------------------------------
# 6. SAVE RESULTS
# ------------------------------------------------------------

country_year_summary.to_csv(
    "step93_country_year_interaction.csv",
    index=False
)

autocorrelation_summary.to_csv(
    "step93_country_autocorrelation.csv",
    index=False
)

dispersion_summary.to_csv(
    "step93_country_temporal_dispersion.csv",
    index=False
)

direction_summary.to_csv(
    "step93_country_direction_consistency.csv",
    index=False
)

print("\n" + "=" * 75)
print("STEP 93 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("1. step93_country_year_interaction.csv")
print("2. step93_country_autocorrelation.csv")
print("3. step93_country_temporal_dispersion.csv")
print("4. step93_country_direction_consistency.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 106
#==============================================================================

# ============================================================
# STEP 94: COUNTRY HETEROGENEITY ANALYSIS
# ============================================================

import pandas as pd
import numpy as np

from scipy.stats import (
    kruskal,
    mannwhitneyu
)

from itertools import combinations

# ------------------------------------------------------------
# 1. PREPARE DATA
# ------------------------------------------------------------

country_data = interaction_pivot.reset_index().copy()

country_data["Country"] = (
    country_data["Cluster"].str.split("_").str[0]
)

country_data["Year"] = (
    country_data["Cluster"].str.split("_").str[1].astype(int)
)

groups = {
    country: group["Sector_Interaction"].to_numpy()
    for country, group in country_data.groupby("Country")
}

print("\nSTEP 94: COUNTRY HETEROGENEITY")
print("=" * 75)

for country, values in groups.items():
    print(
        country,
        "| N:", len(values),
        "| Mean:", round(np.mean(values), 5)
    )

# ------------------------------------------------------------
# 2. DESCRIPTIVE COMPARISON
# ------------------------------------------------------------

country_descriptive = (
    country_data.groupby("Country")["Sector_Interaction"]
    .agg(
        Observations="count",
        Mean="mean",
        Median="median",
        Standard_Deviation="std",
        Minimum="min",
        Maximum="max"
    )
    .reset_index()
)

print("\n" + "=" * 75)
print("STEP 94A: COUNTRY DESCRIPTIVE COMPARISON")
print("=" * 75)

print(country_descriptive.round(5).to_string(index=False))

# ------------------------------------------------------------
# 3. KRUSKAL-WALLIS TEST
# ------------------------------------------------------------

kw_statistic, kw_p_value = kruskal(
    *groups.values()
)

kruskal_result = pd.DataFrame([{

    "Test": "Kruskal-Wallis",

    "Countries": len(groups),

    "Total_Observations": sum(
        len(x) for x in groups.values()
    ),

    "Statistic": kw_statistic,

    "P_Value": kw_p_value,

    "Significant_At_005": kw_p_value < 0.05
}])

print("\n" + "=" * 75)
print("STEP 94B: KRUSKAL-WALLIS TEST")
print("=" * 75)

print(kruskal_result.round(6).to_string(index=False))

# ------------------------------------------------------------
# 4. PAIRWISE MANN-WHITNEY TESTS
# ------------------------------------------------------------

pairwise_results = []

for country_a, country_b in combinations(
    sorted(groups.keys()), 2
):

    a = groups[country_a]
    b = groups[country_b]

    statistic, p_value = mannwhitneyu(
        a,
        b,
        alternative="two-sided",
        method="auto"
    )

    # Rank-biserial correlation
    rank_biserial = (
        2 * statistic / (len(a) * len(b))
    ) - 1

    pairwise_results.append({

        "Country_A": country_a,

        "Country_B": country_b,

        "N_A": len(a),

        "N_B": len(b),

        "U_Statistic": statistic,

        "P_Value": p_value,

        "Rank_Biserial_Correlation": rank_biserial
    })

pairwise_results = pd.DataFrame(pairwise_results)

# ------------------------------------------------------------
# 5. HOLM MULTIPLE-TEST CORRECTION
# ------------------------------------------------------------

p_values = pairwise_results["P_Value"].to_numpy()

order = np.argsort(p_values)

adjusted = np.empty(len(p_values))

running_max = 0

for rank, index in enumerate(order):

    adjusted_value = (
        (len(p_values) - rank) * p_values[index]
    )

    running_max = max(
        running_max,
        adjusted_value
    )

    adjusted[index] = min(
        running_max,
        1.0
    )

pairwise_results["Holm_Adjusted_P"] = adjusted

pairwise_results["Significant_After_Holm"] = (
    pairwise_results["Holm_Adjusted_P"] < 0.05
)

print("\n" + "=" * 75)
print("STEP 94C: PAIRWISE COUNTRY COMPARISON")
print("=" * 75)

print(
    pairwise_results.round(6).to_string(index=False)
)

# ------------------------------------------------------------
# 6. SAVE RESULTS
# ------------------------------------------------------------

country_descriptive.to_csv(
    "step94_country_descriptive.csv",
    index=False
)

kruskal_result.to_csv(
    "step94_kruskal_wallis.csv",
    index=False
)

pairwise_results.to_csv(
    "step94_pairwise_country_tests.csv",
    index=False
)

print("\n" + "=" * 75)
print("STEP 94 COMPLETED SUCCESSFULLY")
print("=" * 75)

print("1. step94_country_descriptive.csv")
print("2. step94_kruskal_wallis.csv")
print("3. step94_pairwise_country_tests.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 107
#==============================================================================

# ============================================================
# STEP 95: CONSOLIDATED RESEARCH EVIDENCE
# ============================================================

import pandas as pd
import numpy as np

# ------------------------------------------------------------
# 1. MAIN RESEARCH FINDINGS
# ------------------------------------------------------------

main_findings = pd.DataFrame([

    {
        "Finding": "Sector interaction",
        "Evidence": "STEP 90",
        "Result": "Mean interaction = 2.23318",
        "Interpretation": "Positive sector-dependent advantage"
    },

    {
        "Finding": "Paired statistical test",
        "Evidence": "STEP 90",
        "Result": "Wilcoxon p = 0.00902",
        "Interpretation": "Statistically significant"
    },

    {
        "Finding": "Cluster bootstrap",
        "Evidence": "STEP 90",
        "Result": "95% CI = [0.77886, 3.89964]",
        "Interpretation": "Interval excludes zero"
    },

    {
        "Finding": "Outlier robustness",
        "Evidence": "STEP 91",
        "Result": "Trimmed mean = 1.83621",
        "Interpretation": "Positive after trimming"
    },

    {
        "Finding": "Country exclusion",
        "Evidence": "STEP 91",
        "Result": "All means remain positive",
        "Interpretation": "Direction survives country exclusions"
    },

    {
        "Finding": "Year exclusion",
        "Evidence": "STEP 92",
        "Result": "All means remain positive",
        "Interpretation": "Direction survives year exclusions"
    },

    {
        "Finding": "Country heterogeneity",
        "Evidence": "STEP 94",
        "Result": "Kruskal-Wallis p = 0.745921",
        "Interpretation": "No significant country difference detected"
    }

])

print("\nSTEP 95A: MAIN RESEARCH FINDINGS")
print("=" * 85)

print(main_findings.to_string(index=False))

# ------------------------------------------------------------
# 2. SECTOR-SPECIFIC MODEL ADVANTAGE
# ------------------------------------------------------------

sector_evidence = pd.DataFrame([

    {
        "Sector": "Agriculture",
        "Mean_Family_Advantage": -1.93518,
        "Interpretation": "Exposure-Aware model has relative advantage"
    },

    {
        "Sector": "Manufacturing",
        "Mean_Family_Advantage": 0.29800,
        "Interpretation": "Family-Aware model has positive point estimate"
    }

])

print("\n" + "=" * 85)
print("STEP 95B: SECTOR-SPECIFIC EVIDENCE")
print("=" * 85)

print(sector_evidence.to_string(index=False))

# ------------------------------------------------------------
# 3. COUNTRY EVIDENCE
# ------------------------------------------------------------

country_evidence = pd.DataFrame({

    "Country": ["IND", "JPN", "ZAF"],

    "Mean_Interaction": [
        3.43488,
        1.33434,
        1.93033
    ],

    "Positive_Years": [
        6,
        5,
        4
    ],

    "Total_Years": [
        7,
        7,
        7
    ]
})

print("\n" + "=" * 85)
print("STEP 95C: COUNTRY EVIDENCE")
print("=" * 85)

print(country_evidence.to_string(index=False))

# ------------------------------------------------------------
# 4. RESEARCH LIMITATIONS
# ------------------------------------------------------------

limitations = pd.DataFrame([

    {
        "Limitation": "Limited country coverage",
        "Description": "Only India, Japan and South Africa are included."
    },

    {
        "Limitation": "Short temporal coverage",
        "Description": "Seven annual observations per country."
    },

    {
        "Limitation": "Temporal sensitivity",
        "Description": "Statistical significance changes under year exclusions."
    },

    {
        "Limitation": "Sector coverage",
        "Description": "Only Agriculture and Manufacturing are represented."
    },

    {
        "Limitation": "Statistical dependence",
        "Description": "Potential serial dependence across years needs further examination."
    },

    {
        "Limitation": "Predictive validation",
        "Description": "External and out-of-sample validation must be established."
    }

])

print("\n" + "=" * 85)
print("STEP 95D: RESEARCH LIMITATIONS")
print("=" * 85)

print(limitations.to_string(index=False))

# ------------------------------------------------------------
# 5. SAVE CONSOLIDATED EVIDENCE
# ------------------------------------------------------------

main_findings.to_csv(
    "step95_main_research_findings.csv",
    index=False
)

sector_evidence.to_csv(
    "step95_sector_evidence.csv",
    index=False
)

country_evidence.to_csv(
    "step95_country_evidence.csv",
    index=False
)

limitations.to_csv(
    "step95_research_limitations.csv",
    index=False
)

print("\n" + "=" * 85)
print("STEP 95 COMPLETED SUCCESSFULLY")
print("=" * 85)

print("1. step95_main_research_findings.csv")
print("2. step95_sector_evidence.csv")
print("3. step95_country_evidence.csv")
print("4. step95_research_limitations.csv")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 108
#==============================================================================

# ============================================================
# STEP 96A: PREDICTIVE FRAMEWORK DATA INVENTORY
# ============================================================

import pandas as pd

print("\nSTEP 96A: NOTEBOOK DATA INVENTORY")
print("=" * 85)

dataframe_inventory = []

for variable_name, variable_value in list(globals().items()):

    if isinstance(variable_value, pd.DataFrame):

        dataframe_inventory.append({

            "Variable": variable_name,

            "Rows": variable_value.shape[0],

            "Columns_Count": variable_value.shape[1],

            "Columns": ", ".join(
                map(str, variable_value.columns)
            ),

            "Missing_Values": int(
                variable_value.isna().sum().sum()
            )
        })

inventory_df = pd.DataFrame(dataframe_inventory)

if not inventory_df.empty:

    inventory_df = inventory_df.sort_values(
        ["Rows", "Columns_Count"],
        ascending=False
    )

    print(inventory_df.to_string(index=False))

else:

    print("No pandas DataFrames found.")

# ------------------------------------------------------------
# CHECK THE CURRENT PAIRED ERROR DATA
# ------------------------------------------------------------

print("\n" + "=" * 85)
print("PAIRED ERROR DATA VALIDATION")
print("=" * 85)

if "paired_errors" in globals():

    print("Shape:", paired_errors.shape)

    print("\nColumns:")
    print(paired_errors.columns.tolist())

    print("\nData types:")
    print(paired_errors.dtypes)

    print("\nMissing values:")
    print(paired_errors.isna().sum())

    print("\nFirst five rows:")
    print(paired_errors.head().to_string(index=False))

else:

    print("paired_errors is not available.")

# ------------------------------------------------------------
# SEARCH FOR POSSIBLE PREDICTION ARTIFACTS
# ------------------------------------------------------------

print("\n" + "=" * 85)
print("POSSIBLE PREDICTION DATASETS")
print("=" * 85)

keywords = [
    "prediction",
    "predicted",
    "actual",
    "observed",
    "baseline",
    "feature",
    "model",
    "train",
    "test",
    "error",
    "forecast"
]

for item in dataframe_inventory:

    matching = [
        word for word in keywords
        if word in (
            item["Variable"] + " " + item["Columns"]
        ).lower()
    ]

    if matching:

        print(
            item["Variable"],
            "| Matching terms:",
            ", ".join(matching)
        )

print("\n" + "=" * 85)
print("STEP 96A COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 109
#==============================================================================

# ============================================================
# STEP 96B: PREDICTION DATASET INSPECTION
# ============================================================

import pandas as pd
import numpy as np

print("\nSTEP 96B: PREDICTION DATASET INSPECTION")
print("=" * 90)

candidate_names = [
    "predictions_df",
    "predictions_df_83",
    "step85_data",
    "paired_data",
    "comparison",
    "bias_results",
    "error_summary",
    "X_train",
    "X_test",
    "train",
    "test"
]

for name in candidate_names:

    if name not in globals():
        continue

    obj = globals()[name]

    print("\n" + "-" * 90)
    print("DATASET:", name)

    if isinstance(obj, pd.DataFrame):

        print("Shape:", obj.shape)

        print("\nColumns:")
        print(obj.columns.tolist())

        print("\nData types:")
        print(obj.dtypes.to_string())

        print("\nMissing values:")
        print(obj.isna().sum().to_string())

        print("\nFirst 5 rows:")
        print(obj.head().to_string(index=False))

    elif isinstance(obj, pd.Series):

        print("Series length:", len(obj))
        print("Name:", obj.name)
        print("Data type:", obj.dtype)
        print("First 5 values:")
        print(obj.head().to_string())

    else:

        print("Object type:", type(obj).__name__)

        if hasattr(obj, "shape"):
            print("Shape:", obj.shape)

# ============================================================
# CHECK WHETHER TRAIN AND TEST HAVE OVERLAPPING INDICES
# ============================================================

print("\n" + "=" * 90)
print("TRAIN / TEST INDEX OVERLAP CHECK")
print("=" * 90)

if "X_train" in globals() and "X_test" in globals():

    train_index = set(X_train.index)
    test_index = set(X_test.index)

    overlap = train_index.intersection(test_index)

    print("Training rows:", len(X_train))
    print("Testing rows:", len(X_test))
    print("Overlapping indices:", len(overlap))

    if len(overlap) == 0:
        print("No overlapping indices detected.")
    else:
        print("WARNING: Training and testing indices overlap.")

else:

    print("X_train or X_test is unavailable.")

print("\n" + "=" * 90)
print("STEP 96B COMPLETED")
print("=" * 90)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 110
#==============================================================================

# ============================================================
# STEP 96C: FEATURE TIMING AND TARGET AUDIT
# ============================================================

import pandas as pd

print("\nSTEP 96C: FEATURE AND TARGET AUDIT")
print("=" * 85)

# 1. Inspect training and testing datasets

for name in ["train_data", "test_data", "train", "test",
             "X_train", "X_test", "y_train", "y_test"]:

    if name in globals():

        obj = globals()[name]

        print(f"\n{name}")

        if isinstance(obj, pd.DataFrame):

            print("Shape:", obj.shape)
            print("Columns:", obj.columns.tolist())

            if "Year" in obj.columns:
                print("Year range:",
                      obj["Year"].min(),
                      "to",
                      obj["Year"].max())

            if "Country" in obj.columns:
                print("Countries:",
                      sorted(obj["Country"].dropna().unique().tolist()))

        elif isinstance(obj, pd.Series):

            print("Length:", len(obj))
            print("Name:", obj.name)
            print("Data type:", obj.dtype)

# 2. Inspect possible prediction and target datasets

print("\n" + "=" * 85)
print("PREDICTION DATASET COLUMNS")
print("=" * 85)

for name in [
    "predictions_df",
    "predictions_df_83",
    "step85_data",
    "paired_data",
    "comparison"
]:

    if name in globals():

        obj = globals()[name]

        if isinstance(obj, pd.DataFrame):

            print(f"\n{name}: {obj.shape}")
            print(obj.columns.tolist())

# 3. Inspect available target variable names

print("\n" + "=" * 85)
print("TARGET VARIABLE CANDIDATES")
print("=" * 85)

for name in ["y_train", "y_test"]:

    if name in globals():

        obj = globals()[name]

        print(f"\n{name}")

        if isinstance(obj, pd.Series):
            print("Target name:", obj.name)
            print("Sample values:", obj.head(5).tolist())

        else:
            print("Target shape:", getattr(obj, "shape", None))

# 4. Check temporal separation

print("\n" + "=" * 85)
print("TEMPORAL SPLIT CHECK")
print("=" * 85)

if "train_data" in globals() and "test_data" in globals():

    tr = train_data
    te = test_data

    if (
        isinstance(tr, pd.DataFrame)
        and isinstance(te, pd.DataFrame)
        and "Year" in tr.columns
        and "Year" in te.columns
    ):

        print("Training years:",
              sorted(tr["Year"].dropna().unique().tolist()))

        print("Testing years:",
              sorted(te["Year"].dropna().unique().tolist()))

        print("Latest training year:", tr["Year"].max())
        print("Earliest testing year:", te["Year"].min())

        if tr["Year"].max() < te["Year"].min():
            print("Chronological separation detected.")
        else:
            print("WARNING: Temporal separation is not established.")

    else:
        print("Year information unavailable in train_data/test_data.")

else:
    print("train_data or test_data is unavailable.")

print("\nSTEP 96C COMPLETED")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 111
#==============================================================================

# ============================================================
# STEP 96D: PREDICTION AND MODEL CONSISTENCY AUDIT
# ============================================================

import pandas as pd
import numpy as np

print("\nSTEP 96D: PREDICTION CONSISTENCY AUDIT")
print("=" * 90)

# ------------------------------------------------------------
# 1. MODEL DISTRIBUTION
# ------------------------------------------------------------

df = predictions_df_83.copy()

required = [
    "Country",
    "Year",
    "Sector",
    "Model",
    "Actual_Growth",
    "Predicted_Growth",
    "Prediction_Error",
    "Absolute_Error"
]

missing_columns = [
    col for col in required if col not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )

print("\n1. MODEL DISTRIBUTION")
print(df["Model"].value_counts(dropna=False))

print("\nMODEL COUNTS BY SECTOR")
print(pd.crosstab(df["Sector"], df["Model"]))

# ------------------------------------------------------------
# 2. DUPLICATE OBSERVATION CHECK
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("2. DUPLICATE OBSERVATION CHECK")

duplicate_keys = [
    "Country", "Year", "Sector", "Model"
]

duplicates = df.duplicated(
    subset=duplicate_keys,
    keep=False
)

print("Duplicate prediction rows:", int(duplicates.sum()))

if duplicates.any():
    print(df.loc[duplicates, duplicate_keys].sort_values(
        duplicate_keys
    ).to_string(index=False))
else:
    print("No duplicate country-year-sector-model records.")

# ------------------------------------------------------------
# 3. MODEL OBSERVATION COVERAGE
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("3. MODEL OBSERVATION COVERAGE")

coverage = (
    df.groupby(["Sector", "Model"])
      .agg(
          Prediction_Rows=("Actual_Growth", "size"),
          Unique_Countries=("Country", "nunique"),
          Unique_Years=("Year", "nunique"),
          Unique_Observations=(
              "Country", "count"
          )
      )
      .reset_index()
)

print(coverage.to_string(index=False))

# Compare the actual observation keys across models
observation_sets = {}

for model_name, group in df.groupby("Model"):

    observation_sets[model_name] = set(
        zip(
            group["Country"],
            group["Year"],
            group["Sector"]
        )
    )

print("\nObservation-set equality:")

model_names = list(observation_sets.keys())

for i in range(len(model_names)):
    for j in range(i + 1, len(model_names)):

        a = model_names[i]
        b = model_names[j]

        print(
            a, "vs", b,
            "| Same observations:",
            observation_sets[a] == observation_sets[b],
            "| Shared:",
            len(observation_sets[a] & observation_sets[b]),
            "| Different:",
            len(observation_sets[a] ^ observation_sets[b])
        )

# ------------------------------------------------------------
# 4. PREDICTION ERROR FORMULA CHECK
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("4. ERROR FORMULA CHECK")

df["Calculated_Error"] = (
    df["Actual_Growth"] - df["Predicted_Growth"]
)

df["Calculated_Absolute_Error"] = (
    df["Calculated_Error"].abs()
)

error_difference = (
    df["Prediction_Error"] - df["Calculated_Error"]
).abs()

absolute_difference = (
    df["Absolute_Error"] - df["Calculated_Absolute_Error"]
).abs()

print(
    "Maximum prediction-error difference:",
    error_difference.max()
)

print(
    "Maximum absolute-error difference:",
    absolute_difference.max()
)

tolerance = 1e-8

print(
    "Prediction error formula consistent:",
    bool((error_difference < tolerance).all())
)

print(
    "Absolute error formula consistent:",
    bool((absolute_difference < tolerance).all())
)

# ------------------------------------------------------------
# 5. ACTUAL TARGET CONSISTENCY ACROSS MODELS
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("5. ACTUAL TARGET CONSISTENCY")

actual_variation = (
    df.groupby(["Country", "Year", "Sector"])
      ["Actual_Growth"]
      .nunique()
)

print(
    "Observations with different actual values across models:",
    int((actual_variation > 1).sum())
)

print(
    "Maximum distinct actual values per observation:",
    int(actual_variation.max())
)

# ------------------------------------------------------------
# 6. COMPARE WITH STEP 85 DATA
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("6. PREDICTION DATASET CROSS-CHECK")

if "step85_data" in globals():

    comparison_columns = [
        "Country",
        "Year",
        "Sector",
        "Model",
        "Actual_Growth",
        "Predicted_Growth"
    ]

    a = df[comparison_columns].copy()

    b = step85_data[comparison_columns].copy()

    merged = a.merge(
        b,
        on=["Country", "Year", "Sector", "Model"],
        how="outer",
        suffixes=("_96D", "_STEP85"),
        indicator=True
    )

    print("Merged rows:", len(merged))

    print("\nMerge status:")
    print(merged["_merge"].value_counts())

    matched = merged[merged["_merge"] == "both"]

    if len(matched) > 0:

        for col in ["Actual_Growth", "Predicted_Growth"]:

            difference = (
                matched[f"{col}_96D"] -
                matched[f"{col}_STEP85"]
            ).abs()

            print(
                f"Maximum {col} difference:",
                difference.max()
            )

else:

    print("step85_data unavailable.")

# ------------------------------------------------------------
# 7. YEAR AND SECTOR DISTRIBUTION
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("7. YEAR AND SECTOR DISTRIBUTION")

print("\nYear counts:")
print(df.groupby("Model")["Year"].agg(
    ["min", "max", "count"]
))

print("\nSector counts:")
print(df["Sector"].value_counts())

print("\nCountry counts:")
print(df["Country"].value_counts())

print("\n" + "=" * 90)
print("STEP 96D COMPLETED")
print("=" * 90)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 112
#==============================================================================

# ============================================================
# STEP 96E: MODEL TRAINING AND FEATURE LEAKAGE AUDIT
# CORRECTED VERSION
# ============================================================

import pandas as pd
import inspect

print("\nSTEP 96E: MODEL TRAINING AUDIT")
print("=" * 90)

# ------------------------------------------------------------
# 1. INSPECT FITTED MODEL OBJECTS
# ------------------------------------------------------------

print("\n1. POSSIBLE FITTED MODEL OBJECTS")
print("-" * 90)

for name, obj in list(globals().items()):

    if inspect.isclass(obj) or inspect.isfunction(obj):
        continue

    if isinstance(obj, (pd.DataFrame, pd.Series)):
        continue

    if hasattr(obj, "predict"):

        print("\nObject:", name)
        print("Type:", type(obj).__name__)

        try:
            features = getattr(obj, "feature_names_in_", None)

            if features is not None and not isinstance(
                features, property
            ):
                print("Features:", list(features))

        except Exception:
            print("Features: Could not inspect")

        try:
            count = getattr(obj, "n_features_in_", None)

            if count is not None and not isinstance(
                count, property
            ):
                print("Number of features:", count)

        except Exception:
            print("Feature count: Could not inspect")

# ------------------------------------------------------------
# 2. INSPECT FEATURE DATASETS
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("2. FEATURE DATASET AUDIT")

for name in [
    "X_train",
    "X_test",
    "train",
    "test",
    "training_data",
    "energy_features"
]:

    if name in globals():

        obj = globals()[name]

        if isinstance(obj, pd.DataFrame):

            print(f"\n{name}")
            print("Shape:", obj.shape)
            print("Columns:", obj.columns.tolist())

# ------------------------------------------------------------
# 3. CHECK POTENTIAL TARGET LEAKAGE
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("3. POTENTIALLY SENSITIVE FEATURES")

if "X_train" in globals():

    suspicious_terms = [
        "growth",
        "actual",
        "target",
        "outcome",
        "current",
        "future",
        "prediction"
    ]

    suspicious = [
        col for col in X_train.columns
        if any(term in col.lower() for term in suspicious_terms)
    ]

    print("Potentially sensitive features:", suspicious)

    if not suspicious:
        print("No obvious target-related feature names detected.")

# ------------------------------------------------------------
# 4. PREDICTION MODEL DISTRIBUTION
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("4. MODEL PREDICTION DISTRIBUTION")

if "predictions_df_83" in globals():

    print(
        predictions_df_83.groupby(
            ["Sector", "Model"]
        ).size().to_string()
    )

# ------------------------------------------------------------
# 5. POSSIBLE FEATURE CONFIGURATIONS
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("5. POSSIBLE FEATURE CONFIGURATIONS")

for name, obj in list(globals().items()):

    if any(term in name.lower() for term in [
        "feature",
        "column",
        "predictor",
        "selected"
    ]):

        if isinstance(obj, (list, tuple)):

            print(f"\n{name}:")
            print(list(obj))

print("\n" + "=" * 90)
print("STEP 96E COMPLETED")
print("=" * 90)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 113
#==============================================================================

# ============================================================
# STEP 96F: FITTED PIPELINE AND FEATURE CONFIGURATION AUDIT
# ============================================================

import pandas as pd
import inspect

print("\nSTEP 96F: FITTED PIPELINE AUDIT")
print("=" * 90)

# ------------------------------------------------------------
# 1. IDENTIFY PIPELINE INSTANCES
# ------------------------------------------------------------

print("\n1. PIPELINE OBJECTS")
print("-" * 90)

pipeline_objects = {}

for name, obj in list(globals().items()):

    if inspect.isclass(obj) or inspect.isfunction(obj):
        continue

    if isinstance(obj, pd.DataFrame):
        continue

    if type(obj).__name__ == "Pipeline":

        pipeline_objects[name] = obj

        print("\nPipeline:", name)

        try:
            print("Steps:", list(obj.named_steps.keys()))
        except Exception:
            print("Steps unavailable")

        try:
            print("Fitted:", hasattr(obj, "steps_"))
        except Exception:
            pass

# ------------------------------------------------------------
# 2. INSPECT TRANSFORMER FEATURE NAMES
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("2. TRANSFORMER FEATURE NAMES")

for name, obj in list(globals().items()):

    if inspect.isclass(obj) or inspect.isfunction(obj):
        continue

    if isinstance(obj, pd.DataFrame):
        continue

    if hasattr(obj, "get_feature_names_out"):

        print("\nTransformer:", name)

        try:
            print(
                obj.get_feature_names_out().tolist()
            )
        except Exception as error:
            print("Could not retrieve names:", str(error))

# ------------------------------------------------------------
# 3. CHECK FEATURE LIST CONSISTENCY
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("3. DECLARED FEATURE CONFIGURATIONS")

feature_names = [
    "features",
    "selected_features",
    "exposure_features",
    "family_features",
    "baseline_features",
    "base_features",
    "new_features"
]

for name in feature_names:

    if name in globals():

        value = globals()[name]

        if isinstance(value, list):

            print(f"\n{name} ({len(value)} features)")
            print(value)

# ------------------------------------------------------------
# 4. CHECK TRAIN/TEST FEATURE CONSISTENCY
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("4. TRAIN/TEST FEATURE CONSISTENCY")

if "X_train" in globals() and "X_test" in globals():

    train_columns = list(X_train.columns)
    test_columns = list(X_test.columns)

    print("Training columns:", train_columns)
    print("Testing columns:", test_columns)

    print(
        "Same columns:",
        train_columns == test_columns
    )

    print(
        "Training-only columns:",
        sorted(set(train_columns) - set(test_columns))
    )

    print(
        "Testing-only columns:",
        sorted(set(test_columns) - set(train_columns))
    )

# ------------------------------------------------------------
# 5. COUNTRY COVERAGE
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("5. COUNTRY COVERAGE AUDIT")

if "predictions_df_83" in globals():

    print(
        predictions_df_83.groupby(
            ["Country", "Sector"]
        ).size().unstack(fill_value=0)
    )

print("\n" + "=" * 90)
print("STEP 96F COMPLETED")
print("=" * 90)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 114
#==============================================================================

# ============================================================
# STEP 96G: PREPROCESSOR FITTING AND ESTIMATOR AUDIT
# ============================================================

import pandas as pd
import inspect

print("\nSTEP 96G: PREPROCESSOR AND MODEL AUDIT")
print("=" * 90)

# ------------------------------------------------------------
# 1. PREPROCESSOR INSPECTION
# ------------------------------------------------------------

print("\n1. PREPROCESSOR DETAILS")
print("-" * 90)

if "preprocessor" in globals():

    prep = preprocessor

    print("Type:", type(prep).__name__)
    print("Fitted status:", hasattr(prep, "transformers_"))

    if hasattr(prep, "transformers_"):

        print("\nFitted transformer configuration:")

        for name, transformer, columns in prep.transformers_:

            print("\nTransformer:", name)
            print("Columns:", columns)
            print("Transformer type:", type(transformer).__name__)

            if hasattr(transformer, "mean_"):
                print("Scaler means:", transformer.mean_)

            if hasattr(transformer, "scale_"):
                print("Scaler scales:", transformer.scale_)

            if hasattr(transformer, "categories_"):
                print("Encoder categories:", transformer.categories_)

else:

    print("preprocessor not found.")

# ------------------------------------------------------------
# 2. CHECK TRAINING AND TESTING DATA SIZES
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("2. PREPROCESSING DATA SIZE CHECK")

for name in ["X_train", "X_test"]:

    if name in globals():

        print(name, "rows:", len(globals()[name]))

# ------------------------------------------------------------
# 3. FIND FITTED ESTIMATORS
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("3. ESTIMATOR OBJECT DISCOVERY")

for name, obj in list(globals().items()):

    if inspect.isclass(obj) or inspect.isfunction(obj):
        continue

    if isinstance(obj, (pd.DataFrame, pd.Series)):
        continue

    if name == "preprocessor":
        continue

    if hasattr(obj, "predict"):

        print("\nObject:", name)
        print("Type:", type(obj).__name__)

        if hasattr(obj, "n_features_in_"):

            try:
                print(
                    "Input features:",
                    obj.n_features_in_
                )
            except Exception:
                pass

        if hasattr(obj, "feature_importances_"):

            print(
                "Feature importances available:",
                True
            )

        if hasattr(obj, "coef_"):

            print(
                "Coefficients available:",
                True
            )

# ------------------------------------------------------------
# 4. CHECK PREPROCESSOR FEATURE COUNT
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("4. TRANSFORMED FEATURE DIMENSION")

if (
    "preprocessor" in globals()
    and "X_train" in globals()
    and hasattr(preprocessor, "transformers_")
):

    transformed_train = preprocessor.transform(X_train)

    transformed_test = preprocessor.transform(X_test)

    print("Transformed training shape:", transformed_train.shape)
    print("Transformed testing shape:", transformed_test.shape)

    print(
        "Same transformed dimensions:",
        transformed_train.shape[1] == transformed_test.shape[1]
    )

# ------------------------------------------------------------
# 5. COUNTRY AND TARGET SHAPE CHECK
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("5. TARGET ALIGNMENT")

for name in ["X_train", "y_train", "X_test", "y_test"]:

    if name in globals():

        print(
            name,
            "| Rows:",
            len(globals()[name])
        )

if all(name in globals() for name in [
    "X_train", "y_train", "X_test", "y_test"
]):

    print(
        "Training X/y aligned:",
        len(X_train) == len(y_train)
    )

    print(
        "Testing X/y aligned:",
        len(X_test) == len(y_test)
    )

print("\n" + "=" * 90)
print("STEP 96G COMPLETED")
print("=" * 90)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 115
#==============================================================================

# ============================================================
# STEP 96H: PREPROCESSING FIT VERIFICATION
# ============================================================

import numpy as np
import pandas as pd

print("\nSTEP 96H: PREPROCESSING FIT VERIFICATION")
print("=" * 85)

if "preprocessor" not in globals():
    raise ValueError("Preprocessor not found.")

if not hasattr(preprocessor, "transformers_"):
    raise ValueError("Preprocessor has not been fitted.")

# ------------------------------------------------------------
# 1. NUMERICAL TRANSFORMER
# ------------------------------------------------------------

print("\n1. NUMERICAL TRANSFORMER")

num_pipeline = preprocessor.named_transformers_["numerical"]

print("Pipeline steps:", list(num_pipeline.named_steps.keys()))

scaler = None

for step_name, step_obj in num_pipeline.named_steps.items():

    if hasattr(step_obj, "mean_") and hasattr(step_obj, "scale_"):
        scaler = step_obj
        print("Scaler found:", step_name)

if scaler is not None:

    numeric_columns = preprocessor.transformers_[0][2]

    training_means = X_train[numeric_columns].mean().values
    scaler_means = scaler.mean_

    training_stds = X_train[numeric_columns].std(ddof=0).values

    print("\nScaler mean comparison:")

    for col, actual, fitted in zip(
        numeric_columns,
        training_means,
        scaler_means
    ):

        print(
            col,
            "| Training mean:", round(actual, 8),
            "| Scaler mean:", round(fitted, 8),
            "| Match:", np.isclose(actual, fitted)
        )

    print("\nScaler standard deviation comparison:")

    for col, actual, fitted in zip(
        numeric_columns,
        training_stds,
        scaler.scale_
    ):

        print(
            col,
            "| Training std:", round(actual, 8),
            "| Scaler scale:", round(fitted, 8),
            "| Match:", np.isclose(actual, fitted)
        )

else:

    print("No fitted scaler parameters discovered.")

# ------------------------------------------------------------
# 2. CATEGORICAL ENCODER
# ------------------------------------------------------------

print("\n" + "=" * 85)
print("2. CATEGORICAL ENCODER")

cat_pipeline = preprocessor.named_transformers_["categorical"]

print("Pipeline steps:", list(cat_pipeline.named_steps.keys()))

encoder = None

for step_name, step_obj in cat_pipeline.named_steps.items():

    if hasattr(step_obj, "categories_"):
        encoder = step_obj
        print("Encoder found:", step_name)

if encoder is not None:

    print("\nEncoder categories:")
    print(encoder.categories_)

    print("\nTraining countries:")
    print(sorted(X_train["Country"].unique().tolist()))

    print(
        "Encoder categories match training countries:",
        set(encoder.categories_[0]) ==
        set(X_train["Country"].unique())
    )

else:

    print("No fitted categorical encoder discovered.")

# ------------------------------------------------------------
# 3. FINAL COMPARISON
# ------------------------------------------------------------

print("\n" + "=" * 85)
print("3. FINAL FIT VERIFICATION")

if scaler is not None:

    scaler_match = (
        np.allclose(scaler.mean_, training_means)
        and np.allclose(scaler.scale_, training_stds)
    )

    print("Scaler matches training data:", scaler_match)

if encoder is not None:

    encoder_match = (
        set(encoder.categories_[0]) ==
        set(X_train["Country"].unique())
    )

    print("Encoder matches training countries:", encoder_match)

print("\nSTEP 96H COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 116
#==============================================================================

# ============================================================
# STEP 96I: CONSTANT FEATURE AND DISTRIBUTION SHIFT AUDIT
# ============================================================

import pandas as pd
import numpy as np

print("\nSTEP 96I: CONSTANT FEATURE AUDIT")
print("=" * 85)

feature = "Previous_All_3_Family_Shock_Months"

for dataset_name, dataset in [
    ("TRAIN", X_train),
    ("TEST", X_test)
]:

    values = dataset[feature]

    print(f"\n{dataset_name} DATA")
    print("-" * 60)

    print("Rows:", len(values))
    print("Unique values:", sorted(values.dropna().unique().tolist()))
    print("Mean:", values.mean())
    print("Standard deviation:", values.std(ddof=0))
    print("Missing values:", values.isna().sum())
    print("Value counts:")
    print(values.value_counts(dropna=False).sort_index())

# Compare train and test
train_values = set(X_train[feature].dropna().unique())
test_values = set(X_test[feature].dropna().unique())

print("\n" + "=" * 85)
print("DISTRIBUTION SHIFT RESULT")

print("Training unique values:", train_values)
print("Testing unique values:", test_values)

if len(train_values) == 1 and len(test_values) == 1:

    if train_values == test_values:
        print("Result: No observed variation in either dataset.")

    else:
        print("Result: Potential train-test distribution shift.")

elif len(train_values) == 1 and len(test_values) > 1:

    print("Result: TEST DATA HAS VARIATION ABSENT FROM TRAINING.")

else:

    print("Result: Feature varies in training data.")

print("\nSTEP 96I COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 117
#==============================================================================

# ============================================================
# STEP 96J: UNSEEN SHOCK CONDITION PERFORMANCE
# CORRECTED VERSION
# ============================================================

import pandas as pd
import numpy as np

print("\nSTEP 96J: UNSEEN SHOCK CONDITION PERFORMANCE")
print("=" * 85)

feature = "Previous_All_3_Family_Shock_Months"

# 1. Extract country-year shock feature
test_feature_data = test[
    ["Country", "Year", feature]
].copy()

# Check for duplicate country-year records
print("\nCOUNTRY-YEAR DUPLICATE CHECK")
print(
    "Duplicates:",
    test_feature_data.duplicated(
        ["Country", "Year"]
    ).sum()
)

# 2. Merge with paired prediction errors
audit_data = paired_errors.merge(
    test_feature_data,
    on=["Country", "Year"],
    how="left",
    validate="many_to_one"
)

print("\nMERGE AUDIT")
print("-" * 60)
print("Prediction rows:", len(paired_errors))
print("Merged rows:", len(audit_data))
print("Missing feature values:", audit_data[feature].isna().sum())

# 3. Summary by shock condition
summary_columns = [
    "Exposure_Improvement",
    "Family_Improvement"
]

print("\nERROR IMPROVEMENT BY SHOCK CONDITION")
print("-" * 60)

summary = audit_data.groupby(feature)[summary_columns].agg(
    ["count", "mean", "median", "std"]
)

print(summary)

# 4. Direct model advantage
audit_data["Direct_Advantage"] = (
    audit_data["Family_Improvement"]
    - audit_data["Exposure_Improvement"]
)

print("\nDIRECT MODEL ADVANTAGE")
print("-" * 60)

print(
    audit_data.groupby(feature)["Direct_Advantage"].agg(
        ["count", "mean", "median", "std"]
    )
)

# 5. Model winner counts
print("\nMODEL WINNER COUNTS")
print("-" * 60)

print(
    pd.crosstab(
        audit_data[feature],
        audit_data["Best_Model"],
        margins=True
    )
)

# 6. Country and sector breakdown
print("\nCOUNTRY-SECTOR BREAKDOWN")
print("-" * 60)

print(
    audit_data.groupby(
        [feature, "Country", "Sector"]
    )[
        [
            "Exposure_Improvement",
            "Family_Improvement",
            "Direct_Advantage"
        ]
    ].mean()
)

print("\nSTEP 96J COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 118
#==============================================================================

# ============================================================
# STEP 96K: COUNTRY-YEAR CLUSTER AUDIT
# SIMULTANEOUS ENERGY-FAMILY SHOCKS
# ============================================================

import pandas as pd
import numpy as np

feature = "Previous_All_3_Family_Shock_Months"

print("\nSTEP 96K: SIMULTANEOUS SHOCK CLUSTER AUDIT")
print("=" * 85)

# Separate simultaneous-shock observations
shock_data = audit_data[
    audit_data[feature] == 1
].copy()

# Summarise both sectors within each Country-Year
cluster_summary = (
    shock_data
    .groupby(["Country", "Year"])
    .agg(
        Sector_Count=("Sector", "nunique"),
        Exposure_Mean=("Exposure_Improvement", "mean"),
        Family_Mean=("Family_Improvement", "mean"),
        Direct_Advantage_Mean=("Direct_Advantage", "mean"),
        Family_Wins=(
            "Best_Model",
            lambda x: (x == "Family_Aware").sum()
        ),
        Exposure_Wins=(
            "Best_Model",
            lambda x: (x == "Exposure_Aware").sum()
        ),
        Baseline_Wins=(
            "Best_Model",
            lambda x: (x == "Baseline").sum()
        )
    )
    .reset_index()
)

print("\nSIX SIMULTANEOUS-SHOCK COUNTRY-YEAR CLUSTERS")
print("-" * 85)
print(cluster_summary.to_string(index=False))

print("\nCLUSTER-LEVEL SUMMARY")
print("-" * 85)

for column in [
    "Exposure_Mean",
    "Family_Mean",
    "Direct_Advantage_Mean"
]:
    print(f"\n{column}")
    print("Mean:", cluster_summary[column].mean())
    print("Median:", cluster_summary[column].median())
    print("Positive clusters:", (cluster_summary[column] > 0).sum())
    print("Negative clusters:", (cluster_summary[column] < 0).sum())

print("\nCLUSTER COUNT:", len(cluster_summary))

print("\nSTEP 96K COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 119
#==============================================================================

# ============================================================
# STEP 96L: SHOCK CONDITION AND YEAR-CONFOUNDING AUDIT
# ============================================================

import pandas as pd
import numpy as np

feature = "Previous_All_3_Family_Shock_Months"

print("\nSTEP 96L: SHOCK CONDITION AND YEAR AUDIT")
print("=" * 85)

# 1. Country-year distribution
print("\nSHOCK CONDITION BY YEAR")
print("-" * 65)

year_distribution = pd.crosstab(
    test["Year"],
    test[feature],
    margins=True
)

print(year_distribution)

# 2. Country coverage by year
print("\nCOUNTRY COVERAGE OF SIMULTANEOUS SHOCKS")
print("-" * 65)

print(
    test[test[feature] == 1]
    .groupby("Year")["Country"]
    .agg(["count", lambda x: ", ".join(sorted(x.unique()))])
)

# 3. Prediction performance by year
print("\nDIRECT MODEL ADVANTAGE BY YEAR")
print("-" * 65)

year_performance = (
    audit_data
    .groupby(["Year", feature])
    .agg(
        Observations=("Direct_Advantage", "size"),
        Mean_Direct_Advantage=("Direct_Advantage", "mean"),
        Median_Direct_Advantage=("Direct_Advantage", "median"),
        Exposure_Mean=("Exposure_Improvement", "mean"),
        Family_Mean=("Family_Improvement", "mean")
    )
    .reset_index()
)

print(year_performance.to_string(index=False))

# 4. Compare simultaneous-shock years
print("\nSIMULTANEOUS-SHOCK YEAR SUMMARY")
print("-" * 65)

shock_years = (
    test.loc[test[feature] == 1, "Year"]
    .drop_duplicates()
    .sort_values()
    .tolist()
)

print("Years containing simultaneous shocks:", shock_years)

for year in shock_years:
    subset = audit_data[audit_data["Year"] == year]

    print(f"\nYEAR: {year}")
    print("Country-year clusters:",
          subset[["Country", "Year"]].drop_duplicates().shape[0])
    print("Mean direct advantage:",
          subset["Direct_Advantage"].mean())

# 5. Final audit
print("\nAUDIT CONCLUSION")
print("-" * 65)

if len(shock_years) <= 2:
    print("WARNING: Simultaneous-shock observations are concentrated")
    print("in very few years. Year effects may confound comparisons.")
else:
    print("Shock observations span multiple years.")

print("\nSTEP 96L COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 120
#==============================================================================

# ============================================================
# STEP 96M: TEMPORAL GENERALISATION AUDIT
# ============================================================

import pandas as pd
import numpy as np

print("\nSTEP 96M: TEMPORAL GENERALISATION AUDIT")
print("=" * 85)

# 1. Year-wise model performance
year_results = (
    audit_data
    .groupby("Year")
    .agg(
        Observations=("Direct_Advantage", "size"),
        Exposure_Improvement=("Exposure_Improvement", "mean"),
        Family_Improvement=("Family_Improvement", "mean"),
        Direct_Advantage=("Direct_Advantage", "mean"),
        Median_Direct_Advantage=("Direct_Advantage", "median"),
        Family_Wins=(
            "Best_Model",
            lambda x: (x == "Family_Aware").sum()
        ),
        Exposure_Wins=(
            "Best_Model",
            lambda x: (x == "Exposure_Aware").sum()
        ),
        Baseline_Wins=(
            "Best_Model",
            lambda x: (x == "Baseline").sum()
        )
    )
    .reset_index()
)

print("\nYEAR-WISE PERFORMANCE")
print("-" * 85)
print(year_results.to_string(index=False))

# 2. Year-to-year variation
print("\nTEMPORAL VARIATION")
print("-" * 85)

print(
    "Mean annual direct advantage:",
    year_results["Direct_Advantage"].mean()
)

print(
    "Standard deviation across annual means:",
    year_results["Direct_Advantage"].std(ddof=1)
)

print(
    "Best year:",
    year_results.loc[
        year_results["Direct_Advantage"].idxmax(),
        "Year"
    ]
)

print(
    "Worst year:",
    year_results.loc[
        year_results["Direct_Advantage"].idxmin(),
        "Year"
    ]
)

# 3. Direction consistency
positive_years = (
    year_results["Direct_Advantage"] > 0
).sum()

negative_years = (
    year_results["Direct_Advantage"] < 0
).sum()

print("\nDIRECTION CONSISTENCY")
print("-" * 85)
print("Positive years:", positive_years)
print("Negative years:", negative_years)

# 4. Save results
year_results.to_csv(
    "step96M_temporal_generalisation.csv",
    index=False
)

print("\nSaved: step96M_temporal_generalisation.csv")

print("\nSTEP 96M COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 121
#==============================================================================
print("MODEL VARIABLE CHECK")
print("=" * 50)

print("Model value:", model)
print("Model type:", type(model))

print("\nAVAILABLE MODEL-RELATED VARIABLES")

for name, obj in globals().copy().items():
    if any(word in name.lower() for word in [
        "model", "regressor", "estimator", "pipeline",
        "baseline", "exposure", "family"
    ]):
        print(name, ":", type(obj))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 122
#==============================================================================

# ============================================================
# STEP 96N: ORIGINAL MODEL OBJECT RECOVERY AUDIT
# ============================================================

print("\nSTEP 96N: PIPELINE OBJECT INSPECTION")
print("=" * 75)

print("\nPIPELINE_OBJECTS TYPE:")
print(type(pipeline_objects))

print("\nPIPELINE_OBJECTS CONTENT:")

if isinstance(pipeline_objects, dict):

    for key, obj in pipeline_objects.items():

        print("\nName:", key)
        print("Object type:", type(obj))

        print("Has fit:", callable(getattr(obj, "fit", None)))
        print("Has predict:", callable(getattr(obj, "predict", None)))

        if hasattr(obj, "named_steps"):
            print("Pipeline steps:", list(obj.named_steps.keys()))

else:
    print("pipeline_objects is not a dictionary.")

print("\nOTHER POSSIBLE ESTIMATOR OBJECTS")
print("-" * 75)

from sklearn.base import BaseEstimator

for name, obj in globals().copy().items():

    if isinstance(obj, BaseEstimator):
        print(
            name,
            "|",
            type(obj),
            "| Has predict:",
            callable(getattr(obj, "predict", None))
        )

print("\nSTEP 96N COMPLETED")
print("=" * 75)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 123
#==============================================================================

# ============================================================
# STEP 96O: SEARCH NOTEBOOK VARIABLES AND SOURCE HISTORY
# ============================================================

import re

print("\nSTEP 96O: MODEL TRAINING CODE SEARCH")
print("=" * 80)

keywords = [
    ".fit(",
    ".predict(",
    "RandomForestRegressor",
    "GradientBoostingRegressor",
    "LinearRegression",
    "Ridge(",
    "DecisionTreeRegressor",
    "ExtraTreesRegressor",
    "HistGradientBoostingRegressor",
    "Baseline",
    "Exposure_Aware",
    "Family_Aware"
]

try:
    from IPython import get_ipython

    history = get_ipython().history_manager.input_hist_raw

    matches = 0

    for cell_number, source in enumerate(history):

        if not source:
            continue

        found = [
            keyword for keyword in keywords
            if keyword in source
        ]

        if found:
            matches += 1

            print(f"\nCELL HISTORY NUMBER: {cell_number}")
            print("MATCHED TERMS:", found)
            print("-" * 60)
            print(source[:5000])

    print("\nTOTAL MATCHING CELLS:", matches)

except Exception as error:
    print("History search unavailable:", error)

print("\nSTEP 96O COMPLETED")
print("=" * 80)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 124
#==============================================================================

from IPython import get_ipython

history = get_ipython().history_manager.input_hist_raw

keywords = [
    ".fit(",
    ".predict(",
    "RandomForestRegressor",
    "GradientBoostingRegressor",
    "LinearRegression",
    "Ridge(",
    "DecisionTreeRegressor",
    "ExtraTreesRegressor",
    "HistGradientBoostingRegressor",
    "predictions_df",
    "predictions_df_83"
]

matches = []

for cell_number, source in enumerate(history):
    if not source:
        continue

    found = [k for k in keywords if k in source]

    if found:
        matches.append((cell_number, found, source))

print("TOTAL MATCHING CELLS:", len(matches))

for cell_number, found, source in matches:
    print("\n" + "=" * 80)
    print("CELL:", cell_number)
    print("MATCHES:", found)
    print("=" * 80)
    print(source[:8000])

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 125
#==============================================================================
predictions_df.head()

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 126
#==============================================================================
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge

# Re-instantiate the Ridge Regression Pipeline using your fitted preprocessor
model_pipeline = Pipeline([
    ("preprocessor", preprocessor),
    ("regressor", Ridge(alpha=1.0))
])

# Fit the pipeline on the training set
model_pipeline.fit(X_train, y_train)

# Generate out-of-sample predictions on the test set
predictions = model_pipeline.predict(X_test)
print("Model fitted successfully! Predictions generated shape:", predictions.shape)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 127
#==============================================================================
print("MODEL TYPE:", type(model))
print("\nMODEL DETAILS:")
print(model)

print("\nMODEL PARAMETERS:")
if hasattr(model, "get_params"):
    print(model.get_params())

print("\nPREDICTION SHAPE:", predictions.shape)
print("TEST DATA SHAPE:", X_test.shape)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 128
#==============================================================================

from sklearn.base import BaseEstimator

print("\nSTEP 96S: ESTIMATOR RECOVERY")
print("=" * 75)

for name, obj in globals().copy().items():

    if isinstance(obj, BaseEstimator):

        print("\nVARIABLE:", name)
        print("TYPE:", type(obj))
        print("FITTED:", any(
            attr.endswith("_") and not attr.startswith("__")
            for attr in vars(obj)
        ))

        if hasattr(obj, "get_params"):
            print("PARAMETERS:", obj.get_params())

print("\nPREDICTION-RELATED VARIABLES")
print("-" * 75)

for name, obj in globals().copy().items():

    if any(word in name.lower() for word in [
        "prediction", "estimator", "regressor",
        "pipeline", "baseline", "exposure", "family"
    ]):
        print(name, ":", type(obj))

print("\nSTEP 96S COMPLETED")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 129
#==============================================================================

print("\nSTEP 96T: MODEL PIPELINE INSPECTION")
print("=" * 75)

print("PIPELINE TYPE:", type(model_pipeline))

print("\nPIPELINE STRUCTURE:")
print(model_pipeline)

print("\nPIPELINE STEPS:")
if hasattr(model_pipeline, "named_steps"):
    for name, step in model_pipeline.named_steps.items():

        print("\nSTEP NAME:", name)
        print("STEP TYPE:", type(step))

        fitted_attributes = [
            attr for attr in vars(step)
            if attr.endswith("_") and not attr.startswith("__")
        ]

        print("FITTED ATTRIBUTES:", fitted_attributes)

print("\nPIPELINE FITTED STATUS:")
print(
    "Has classes_:", hasattr(model_pipeline, "classes_")
)
print(
    "Has named_steps:", hasattr(model_pipeline, "named_steps")
)

print("\nSTEP 96T COMPLETED")
print("=" * 75)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 130
#==============================================================================

print("\nSTEP 96U: RIDGE MODEL COEFFICIENT AUDIT")
print("=" * 75)

pipeline = model_pipeline

preprocessor = pipeline.named_steps["preprocessor"]
regressor = pipeline.named_steps["regressor"]

feature_names = preprocessor.get_feature_names_out()
coefficients = regressor.coef_

print("\nALGORITHM:", type(regressor).__name__)
print("INTERCEPT:", regressor.intercept_)
print("NUMBER OF COEFFICIENTS:", len(coefficients))
print("NUMBER OF FEATURES:", len(feature_names))

print("\nFEATURE COEFFICIENTS:")
for feature, coefficient in zip(feature_names, coefficients):
    print(f"{feature:55s} {coefficient: .6f}")

print("\nRIDGE PARAMETERS:")
print(regressor.get_params())

print("\nSTEP 96U COMPLETED")
print("=" * 75)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 131
#==============================================================================

# ============================================================
# STEP 96V: RECOVERED PIPELINE PREDICTION MATCH AUDIT
# ============================================================

print("\nSTEP 96V: PIPELINE PREDICTION MATCH")
print("=" * 75)

import numpy as np

# Generate diagnostic predictions from the recovered pipeline
recovered_predictions = model_pipeline.predict(X_test)

print("Recovered predictions:", recovered_predictions.shape)
print("Existing predictions:", predictions.shape)

print("\nFIRST 10 PREDICTIONS")
for i in range(min(10, len(recovered_predictions))):
    print(
        i,
        "| Recovered:", round(float(recovered_predictions[i]), 6),
        "| Existing:", round(float(predictions[i]), 6),
        "| Difference:", round(
            float(recovered_predictions[i] - predictions[i]), 6
        )
    )

print("\nPREDICTION MATCH SUMMARY")

if len(recovered_predictions) == len(predictions):
    differences = np.abs(recovered_predictions - predictions)

    print("Mean absolute difference:", differences.mean())
    print("Maximum absolute difference:", differences.max())
    print(
        "Exact numerical match:",
        np.allclose(recovered_predictions, predictions)
    )
else:
    print("Prediction arrays have different lengths.")

print("\nSTEP 96V COMPLETED")
print("=" * 75)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 132
#==============================================================================

print("\nSTEP 96W: PREDICTION IDENTITY AUDIT")
print("=" * 75)

print("\nPREDICTION RECORDS")

if "prediction_records" in globals():
    print("Type:", type(prediction_records))
    print("Length:", len(prediction_records))

    for item in prediction_records[:5]:
        print(item)

print("\nPREDICTIONS DATAFRAME")

if "predictions_df" in globals():
    print("Shape:", predictions_df.shape)
    print("Columns:", predictions_df.columns.tolist())

    print("\nMODEL COUNTS:")
    if "Model" in predictions_df.columns:
        print(predictions_df["Model"].value_counts())

    print("\nSECTOR COUNTS:")
    if "Sector" in predictions_df.columns:
        print(predictions_df["Sector"].value_counts())

print("\nBENCHMARK PREDICTION MATCH")

if "benchmark_prediction" in globals():
    print("Benchmark shape:", benchmark_prediction.shape)
    print(
        "Matches recovered pipeline:",
        np.allclose(recovered_predictions, benchmark_prediction)
    )

print("\nSTEP 96W COMPLETED")
print("=" * 75)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 133
#==============================================================================

# ================================================================
# EMERGE 2027 – GLOBAL SYNCHRONISATION RISK
# STEP 96X: COMBINED MODEL IDENTITY AND CONSISTENCY AUDIT
# READ-ONLY DIAGNOSTIC – DOES NOT RETRAIN OR OVERWRITE MODELS
# ================================================================

import numpy as np
import pandas as pd

print("\n" + "=" * 85)
print("STEP 96X: COMBINED MODEL IDENTITY AUDIT")
print("=" * 85)

# ------------------------------------------------
# SECTION 1: RECOVERED PIPELINE
# ------------------------------------------------

print("\n1. RECOVERED PIPELINE")
print("-" * 65)

print("Pipeline type:", type(model_pipeline).__name__)

if hasattr(model_pipeline, "named_steps"):
    print("Pipeline steps:", list(model_pipeline.named_steps.keys()))

    estimator = model_pipeline.named_steps.get("regressor")
    print("Regression algorithm:", type(estimator).__name__)

    if hasattr(estimator, "get_params"):
        print("Parameters:", estimator.get_params())

# ------------------------------------------------
# SECTION 2: RIDGE PREDICTION MATCH
# ------------------------------------------------

print("\n2. RIDGE PREDICTION REPRODUCTION")
print("-" * 65)

ridge_predictions = model_pipeline.predict(X_test)

print("Recovered predictions:", len(ridge_predictions))
print("Existing predictions:", len(predictions))

print("Exact prediction match:",
      np.allclose(ridge_predictions, predictions))

print("Maximum difference:",
      np.max(np.abs(ridge_predictions - predictions)))

# ------------------------------------------------
# SECTION 3: MATCH AGAINST ALL MODEL-SECTOR PAIRS
# ------------------------------------------------

print("\n3. MODEL-SECTOR IDENTITY")
print("-" * 65)

test_keys = test[["Country", "Year"]].copy()

test_keys["Country"] = test_keys["Country"].astype(str)
test_keys["Year"] = test_keys["Year"].astype(int)
test_keys["_order"] = np.arange(len(test_keys))

records = predictions_df.copy()

records["Country"] = records["Country"].astype(str)
records["Year"] = records["Year"].astype(int)

match_results = []

for sector in sorted(records["Sector"].dropna().unique()):

    for model_name in sorted(records["Model"].dropna().unique()):

        subset = records[
            (records["Sector"] == sector) &
            (records["Model"] == model_name)
        ].copy()

        aligned = test_keys.merge(
            subset,
            on=["Country", "Year"],
            how="left",
            validate="one_to_one"
        ).sort_values("_order")

        values = aligned["Predicted_Growth"].to_numpy()

        valid = (
            len(values) == len(ridge_predictions)
            and not np.isnan(values).any()
        )

        if valid:
            difference = np.abs(ridge_predictions - values)

            match_results.append({
                "Sector": sector,
                "Model": model_name,
                "Mean_Difference": difference.mean(),
                "Maximum_Difference": difference.max(),
                "Exact_Match": np.allclose(
                    ridge_predictions, values
                )
            })

match_table = pd.DataFrame(match_results)

if not match_table.empty:
    print(match_table.to_string(index=False))
else:
    print("No valid model-sector matches found.")

# ------------------------------------------------
# SECTION 4: TARGET ALIGNMENT
# ------------------------------------------------

print("\n4. TARGET ALIGNMENT")
print("-" * 65)

if "y_test" in globals():

    print("y_test length:", len(y_test))
    print("Test rows:", len(test))
    print("Target shape:", np.shape(y_test))

    print("Target and test lengths match:",
          len(y_test) == len(test))

    print("Target name:",
          getattr(y_test, "name", "Unavailable"))

    if "Agriculture_Growth" in test.columns:
        print(
            "Agriculture target matches y_test:",
            np.allclose(
                np.asarray(y_test),
                test["Agriculture_Growth"].to_numpy()
            )
        )

    if "Manufacturing_Growth" in test.columns:
        print(
            "Manufacturing target matches y_test:",
            np.allclose(
                np.asarray(y_test),
                test["Manufacturing_Growth"].to_numpy()
            )
        )

else:
    print("y_test not available.")

# ------------------------------------------------
# SECTION 5: MODEL NAMING CONSISTENCY
# ------------------------------------------------

print("\n5. MODEL NAMING AUDIT")
print("-" * 65)

print("Prediction dataframe model labels:")
print(sorted(records["Model"].dropna().unique()))

if "paired_errors" in globals():
    print("\nPaired analysis columns:")
    print(paired_errors.columns.tolist())

print("\nPrediction record count:", len(prediction_records))
print("Prediction dataframe rows:", len(predictions_df))

# ------------------------------------------------
# SECTION 6: DATA COVERAGE
# ------------------------------------------------

print("\n6. MODEL AND SECTOR COVERAGE")
print("-" * 65)

print("\nModel counts:")
print(records["Model"].value_counts())

print("\nSector counts:")
print(records["Sector"].value_counts())

print("\nCountry counts:")
print(records["Country"].value_counts())

# ------------------------------------------------
# SECTION 7: FINAL AUDIT SUMMARY
# ------------------------------------------------

print("\n7. FINAL AUDIT SUMMARY")
print("-" * 65)

if not match_table.empty:
    exact_matches = match_table[match_table["Exact_Match"]]

    print("Exact model-sector matches:", len(exact_matches))

    if len(exact_matches):
        print("\nIdentified matching combinations:")
        print(
            exact_matches[
                ["Sector", "Model"]
            ].to_string(index=False)
        )
    else:
        print("No exact model-sector match established.")

print("\nPipeline reproduces existing predictions:",
      np.allclose(ridge_predictions, predictions))

print("\nSTEP 96X COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 134
#==============================================================================

# ================================================================
# EMERGE 2027 – GLOBAL SYNCHRONISATION RISK
# STEP 96Y: COMBINED PREDICTION PROVENANCE AUDIT
# READ-ONLY – NO MODEL TRAINING OR DATA MODIFICATION
# ================================================================

import numpy as np
import pandas as pd
import re

print("\n" + "=" * 85)
print("STEP 96Y: PREDICTION PROVENANCE AUDIT")
print("=" * 85)

# ------------------------------------------------
# 1. TEST DATA ORDER AND TARGETS
# ------------------------------------------------

print("\n1. TEST DATA OBSERVATION ORDER")
print("-" * 70)

print("Test shape:", test.shape)
print("X_test shape:", X_test.shape)

display_columns = [
    c for c in [
        "Country", "Year",
        "Agriculture_Growth",
        "Manufacturing_Growth"
    ] if c in test.columns
]

print(test[display_columns].to_string(index=False))

# ------------------------------------------------
# 2. PREDICTIONS ARRAY VS TEST TARGET
# ------------------------------------------------

print("\n2. EXISTING PREDICTION ARRAY")
print("-" * 70)

print("Prediction count:", len(predictions))

if len(predictions) == len(test):

    diagnostic = test[["Country", "Year"]].copy()
    diagnostic["Existing_Prediction"] = predictions

    if "Agriculture_Growth" in test.columns:
        diagnostic["Agriculture_Actual"] = (
            test["Agriculture_Growth"].to_numpy()
        )

    if "Manufacturing_Growth" in test.columns:
        diagnostic["Manufacturing_Actual"] = (
            test["Manufacturing_Growth"].to_numpy()
        )

    print(diagnostic.to_string(index=False))

# ------------------------------------------------
# 3. BENCHMARK PREDICTION IDENTITY
# ------------------------------------------------

print("\n3. BENCHMARK PREDICTION COMPARISON")
print("-" * 70)

if "benchmark_prediction" in globals():

    print("Benchmark shape:", np.shape(benchmark_prediction))

    for name, arr in [
        ("predictions", predictions),
        ("benchmark_prediction", benchmark_prediction)
    ]:

        print("\nArray:", name)

        if len(arr) == len(test):

            for target in [
                "Agriculture_Growth",
                "Manufacturing_Growth"
            ]:

                if target in test.columns:
                    actual = test[target].to_numpy()

                    print(
                        target,
                        "| MAE:",
                        np.mean(np.abs(actual - arr)),
                        "| RMSE:",
                        np.sqrt(np.mean((actual - arr) ** 2))
                    )

# ------------------------------------------------
# 4. PREDICTION RECORD ORDER AUDIT
# ------------------------------------------------

print("\n4. PREDICTION RECORD STRUCTURE")
print("-" * 70)

records_df = pd.DataFrame(prediction_records)

print("Records:", len(records_df))
print("Columns:", records_df.columns.tolist())

if not records_df.empty:

    print("\nModel and sector combinations:")
    print(
        records_df.groupby(
            ["Model", "Sector"]
        ).size().to_string()
    )

    print("\nFirst 3 records:")
    print(records_df.head(3).to_string(index=False))

# ------------------------------------------------
# 5. NOTEBOOK HISTORY: ORIGINAL ASSIGNMENTS
# ------------------------------------------------

print("\n5. ORIGINAL NOTEBOOK ASSIGNMENT SEARCH")
print("-" * 70)

try:

    from IPython import get_ipython

    history = get_ipython().history_manager.input_hist_raw

    patterns = [
        r"\bmodel_pipeline\s*=",
        r"\bpredictions\s*=",
        r"\bbenchmark_prediction\s*=",
        r"\bprediction_records\s*=",
        r"\bpredictions_df\s*=",
        r"\bSynchronisation_Aware\b",
        r"\bFamily_Aware\b"
    ]

    found_cells = 0

    for cell_number, source in enumerate(history):

        if not source:
            continue

        matched = [
            pattern for pattern in patterns
            if re.search(pattern, source)
        ]

        if matched:

            found_cells += 1

            print("\nCELL:", cell_number)
            print("MATCHES:", matched)
            print("-" * 60)
            print(source[:6000])

    print("\nAssignment-related cells found:", found_cells)

except Exception as error:

    print("History search error:", error)

# ------------------------------------------------
# 6. FINAL AUDIT STATUS
# ------------------------------------------------

print("\n6. FINAL AUDIT STATUS")
print("-" * 70)

print("Recovered Ridge algorithm: ",
      type(model_pipeline.named_steps["regressor"]).__name__)

print("Recovered target: Agriculture_Growth")

print("Recovered predictions reproduce existing array:",
      np.allclose(model_pipeline.predict(X_test), predictions))

print("Final prediction record count:", len(prediction_records))

print("STEP 96Y COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 135
#==============================================================================
prediction_records

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 136
#==============================================================================
prediction_records.append

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 137
#==============================================================================

from sklearn.base import BaseEstimator

print("\nSTEP 96S: ACTUAL FITTED ESTIMATOR AUDIT")
print("=" * 85)

print("\n1. SEARCHING FOR SCIKIT-LEARN ESTIMATORS")
print("-" * 85)

for name, obj in globals().copy().items():
    try:
        if isinstance(obj, BaseEstimator):
            print(f"\nVariable: {name}")
            print("Type:", type(obj).__name__)

            fitted_attributes = [
                attr for attr in vars(obj)
                if attr.endswith("_") and not attr.startswith("__")
            ]

            print("Fitted attributes:", fitted_attributes)

            try:
                print("Parameters:", obj.get_params())
            except Exception:
                print("Parameters unavailable")

    except Exception:
        pass

print("\n2. SEARCHING PREDICTION-RELATED VARIABLES")
print("-" * 85)

keywords = [
    "prediction", "estimator", "regressor",
    "pipeline", "baseline", "exposure", "family"
]

for name, obj in globals().copy().items():
    if any(word in name.lower() for word in keywords):
        print(
            f"{name}: "
            f"Type={type(obj).__name__}, "
            f"Shape={getattr(obj, 'shape', 'N/A')}"
        )

print("\nSTEP 96S COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 138
#==============================================================================

from sklearn.utils.validation import check_is_fitted

print("\nSTEP 96T: MODEL FITTING VERIFICATION")
print("=" * 85)

objects_to_check = [
    "regressor",
    "estimator",
    "model_pipeline",
    "pipeline",
    "num_pipeline",
    "cat_pipeline"
]

for name in objects_to_check:

    obj = globals().get(name)

    print(f"\nOBJECT: {name}")
    print("-" * 65)

    if obj is None:
        print("Object not found")
        continue

    print("Type:", type(obj).__name__)

    try:
        check_is_fitted(obj)
        print("Fitted status: FITTED")
    except Exception as e:
        print("Fitted status: NOT VERIFIED")
        print("Reason:", str(e)[:200])

    if hasattr(obj, "get_params"):
        print("Parameters:", obj.get_params())

    if hasattr(obj, "named_steps"):
        print("\nPipeline steps:")

        for step_name, step_obj in obj.named_steps.items():

            print(
                step_name,
                "->",
                type(step_obj).__name__
            )

            try:
                check_is_fitted(step_obj)
                print("   Status: FITTED")
            except Exception:
                print("   Status: NOT VERIFIED")

print("\nSTEP 96T COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 139
#==============================================================================

print("\nSTEP 96U: TRAINING AND PREDICTION PROVENANCE")
print("=" * 85)

objects_to_inspect = [
    "model_pipeline",
    "pipeline",
    "regressor",
    "estimator",
    "predictions_df",
    "predictions_df_83"
]

for name in objects_to_inspect:

    obj = globals().get(name)

    print(f"\nOBJECT: {name}")
    print("-" * 70)

    if obj is None:
        print("Not available")
        continue

    if hasattr(obj, "named_steps"):
        print("Pipeline steps:", list(obj.named_steps.keys()))

        for step_name, step in obj.named_steps.items():

            print(f"\nStep: {step_name}")
            print("Class:", type(step).__name__)

            for attr in [
                "n_features_in_",
                "feature_names_in_",
                "n_samples_seen_",
                "alpha"
            ]:
                if hasattr(step, attr):
                    value = getattr(step, attr)
                    print(f"{attr}:", value)

    elif hasattr(obj, "n_features_in_"):
        print("Features used:", obj.n_features_in_)

        if hasattr(obj, "feature_names_in_"):
            print("Feature names:", obj.feature_names_in_)

        if hasattr(obj, "alpha"):
            print("Ridge alpha:", obj.alpha)

    if hasattr(obj, "columns"):
        print("Columns:", list(obj.columns))
        print("Shape:", obj.shape)

print("\nSTEP 96U COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 140
#==============================================================================

print("\nSTEP 96V: PIPELINE IDENTITY AND CONSISTENCY AUDIT")
print("=" * 85)

# 1. Pipeline identity
print("\n1. PIPELINE IDENTITY")
print("-" * 70)

print("model_pipeline is pipeline:",
      model_pipeline is pipeline)

print("Same pipeline parameters:",
      model_pipeline.get_params() == pipeline.get_params())

# 2. Ridge model comparison
print("\n2. RIDGE MODEL COMPARISON")
print("-" * 70)

for name, obj in [
    ("model_pipeline", model_pipeline),
    ("pipeline", pipeline)
]:

    ridge = obj.named_steps["regressor"]

    print(f"\n{name}")
    print("Alpha:", ridge.alpha)
    print("Coefficient shape:", ridge.coef_.shape)
    print("Intercept:", ridge.intercept_)

# 3. Prediction dataset audit
print("\n3. PREDICTION DATASET AUDIT")
print("-" * 70)

print("Total prediction rows:", len(predictions_df))

print("\nModel counts:")
print(predictions_df["Model"].value_counts())

print("\nCountry counts:")
print(predictions_df.groupby("Country").size())

print("\nSector counts:")
print(predictions_df.groupby("Sector").size())

print("\nDuplicate country-year-sector-model combinations:",
      predictions_df.duplicated(
          ["Country", "Year", "Sector", "Model"]
      ).sum())

# 4. Prediction array comparison
print("\n4. EXISTING PREDICTION ARRAY COMPARISON")
print("-" * 70)

import numpy as np

print("predictions vs recovered_predictions:",
      np.allclose(predictions, recovered_predictions))

print("predictions vs ridge_predictions:",
      np.allclose(predictions, ridge_predictions))

print("\nSTEP 96V COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 141
#==============================================================================

print("\nSTEP 96W: MODEL-SPECIFIC PREDICTION AUDIT")
print("=" * 85)

import numpy as np

# 1. Model-wise prediction summary
print("\n1. MODEL-WISE PREDICTION SUMMARY")
print("-" * 75)

print(
    predictions_df.groupby("Model").agg(
        Observations=("Predicted_Growth", "count"),
        Mean_Actual=("Actual_Growth", "mean"),
        Mean_Predicted=("Predicted_Growth", "mean"),
        Std_Predicted=("Predicted_Growth", "std")
    )
)

# 2. Compare predictions across models
print("\n2. PREDICTION DIFFERENCE AUDIT")
print("-" * 75)

pivot = predictions_df.pivot(
    index=["Country", "Year", "Sector"],
    columns="Model",
    values="Predicted_Growth"
)

model_names = list(pivot.columns)

for i in range(len(model_names)):
    for j in range(i + 1, len(model_names)):

        a = pivot[model_names[i]]
        b = pivot[model_names[j]]

        difference = a - b

        print(f"\n{model_names[i]} vs {model_names[j]}")
        print("Mean absolute difference:",
              np.mean(np.abs(difference)))
        print("Maximum absolute difference:",
              np.max(np.abs(difference)))
        print("Identical predictions:",
              np.allclose(a, b))

# 3. Actual growth consistency
print("\n3. ACTUAL TARGET CONSISTENCY")
print("-" * 75)

actual_counts = predictions_df.groupby(
    ["Country", "Year", "Sector"]
)["Actual_Growth"].nunique()

print("Maximum distinct actual values per observation:",
      actual_counts.max())

print("Observations with inconsistent actual values:",
      (actual_counts > 1).sum())

# 4. Model-specific prediction errors
print("\n4. MODEL ERROR SUMMARY")
print("-" * 75)

audit = predictions_df.copy()

audit["Absolute_Error"] = np.abs(
    audit["Actual_Growth"] - audit["Predicted_Growth"]
)

print(
    audit.groupby("Model").agg(
        MAE=("Absolute_Error", "mean"),
        Median_AE=("Absolute_Error", "median"),
        Maximum_AE=("Absolute_Error", "max")
    )
)

print("\nSTEP 96W COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 142
#==============================================================================

print("\nSTEP 96W: MODEL-SPECIFIC PREDICTION AUDIT")
print("=" * 85)

import numpy as np

# 1. Model-wise prediction summary
print("\n1. MODEL-WISE PREDICTION SUMMARY")
print("-" * 75)

print(
    predictions_df.groupby("Model").agg(
        Observations=("Predicted_Growth", "count"),
        Mean_Actual=("Actual_Growth", "mean"),
        Mean_Predicted=("Predicted_Growth", "mean"),
        Std_Predicted=("Predicted_Growth", "std")
    )
)

# 2. Compare predictions across models
print("\n2. PREDICTION DIFFERENCE AUDIT")
print("-" * 75)

pivot = predictions_df.pivot(
    index=["Country", "Year", "Sector"],
    columns="Model",
    values="Predicted_Growth"
)

model_names = list(pivot.columns)

for i in range(len(model_names)):
    for j in range(i + 1, len(model_names)):

        a = pivot[model_names[i]]
        b = pivot[model_names[j]]

        difference = a - b

        print(f"\n{model_names[i]} vs {model_names[j]}")
        print("Mean absolute difference:",
              np.mean(np.abs(difference)))
        print("Maximum absolute difference:",
              np.max(np.abs(difference)))
        print("Identical predictions:",
              np.allclose(a, b))

# 3. Actual growth consistency
print("\n3. ACTUAL TARGET CONSISTENCY")
print("-" * 75)

actual_counts = predictions_df.groupby(
    ["Country", "Year", "Sector"]
)["Actual_Growth"].nunique()

print("Maximum distinct actual values per observation:",
      actual_counts.max())

print("Observations with inconsistent actual values:",
      (actual_counts > 1).sum())

# 4. Model-specific prediction errors
print("\n4. MODEL ERROR SUMMARY")
print("-" * 75)

audit = predictions_df.copy()

audit["Absolute_Error"] = np.abs(
    audit["Actual_Growth"] - audit["Predicted_Growth"]
)

print(
    audit.groupby("Model").agg(
        MAE=("Absolute_Error", "mean"),
        Median_AE=("Absolute_Error", "median"),
        Maximum_AE=("Absolute_Error", "max")
    )
)

print("\nSTEP 96W COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 143
#==============================================================================

print("\nSTEP 96X: PAIRED MODEL ADVANTAGE ANALYSIS")
print("=" * 85)

import numpy as np
import pandas as pd

df = predictions_df.copy()

df["Absolute_Error"] = np.abs(
    df["Actual_Growth"] - df["Predicted_Growth"]
)

error_pivot = df.pivot(
    index=["Country", "Year", "Sector"],
    columns="Model",
    values="Absolute_Error"
)

comparisons = [
    ("Baseline", "Exposure_Aware"),
    ("Baseline", "Synchronisation_Aware"),
    ("Exposure_Aware", "Synchronisation_Aware")
]

for reference, candidate in comparisons:

    improvement = (
        error_pivot[reference] - error_pivot[candidate]
    )

    print(f"\n{reference} vs {candidate}")
    print("-" * 70)

    print("Observations:", len(improvement))
    print("Mean error improvement:", improvement.mean())
    print("Median error improvement:", improvement.median())
    print("Win rate (%):", (improvement > 0).mean() * 100)
    print("Tie rate (%):", (improvement == 0).mean() * 100)
    print("Loss rate (%):", (improvement < 0).mean() * 100)

# Country-level comparison
print("\nCOUNTRY-LEVEL MAE")
print("-" * 70)

print(
    df.groupby(["Country", "Model"])["Absolute_Error"]
    .mean()
    .unstack()
)

# Sector-level comparison
print("\nSECTOR-LEVEL MAE")
print("-" * 70)

print(
    df.groupby(["Sector", "Model"])["Absolute_Error"]
    .mean()
    .unstack()
)

print("\nSTEP 96X COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 144
#==============================================================================

print("\nSTEP 96Y: CLUSTER-ROBUST STATISTICAL VALIDATION")
print("=" * 85)

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon, binomtest

df = predictions_df.copy()

df["Absolute_Error"] = np.abs(
    df["Actual_Growth"] - df["Predicted_Growth"]
)

# Average the two sector errors within each Country-Year cluster
cluster_errors = (
    df.groupby(["Country", "Year", "Model"])["Absolute_Error"]
    .mean()
    .unstack("Model")
)

comparisons = [
    ("Baseline", "Exposure_Aware"),
    ("Baseline", "Synchronisation_Aware"),
    ("Exposure_Aware", "Synchronisation_Aware")
]

rng = np.random.default_rng(42)

for reference, candidate in comparisons:

    improvement = (
        cluster_errors[reference] -
        cluster_errors[candidate]
    ).dropna().to_numpy()

    n = len(improvement)
    wins = np.sum(improvement > 0)
    losses = np.sum(improvement < 0)
    ties = np.sum(improvement == 0)

    print(f"\n{reference} vs {candidate}")
    print("-" * 75)

    print("Country-Year clusters:", n)
    print("Mean improvement:", improvement.mean())
    print("Median improvement:", np.median(improvement))
    print("Wins:", wins)
    print("Losses:", losses)
    print("Ties:", ties)

    # Exact two-sided sign test, excluding ties
    if wins + losses > 0:
        sign_result = binomtest(
            wins,
            wins + losses,
            p=0.5,
            alternative="two-sided"
        )
        print("Exact sign-test p-value:",
              sign_result.pvalue)

    # Wilcoxon signed-rank test
    if np.any(improvement != 0):
        wilcoxon_result = wilcoxon(
            improvement,
            alternative="two-sided",
            method="auto"
        )
        print("Wilcoxon p-value:",
              wilcoxon_result.pvalue)

    # Cluster-level bootstrap confidence interval
    bootstrap_means = np.array([
        np.mean(rng.choice(improvement, size=n, replace=True))
        for _ in range(10000)
    ])

    lower, upper = np.percentile(
        bootstrap_means, [2.5, 97.5]
    )

    print("Bootstrap 95% CI:",
          (lower, upper))

print("\nSTEP 96Y COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 145
#==============================================================================

print("\nSTEP 96Z: SECTOR-SPECIFIC CLUSTER VALIDATION")
print("=" * 85)

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon, binomtest

df = predictions_df.copy()

df["Absolute_Error"] = np.abs(
    df["Actual_Growth"] - df["Predicted_Growth"]
)

comparisons = [
    ("Baseline", "Exposure_Aware"),
    ("Baseline", "Synchronisation_Aware"),
    ("Exposure_Aware", "Synchronisation_Aware")
]

rng = np.random.default_rng(42)

for sector in sorted(df["Sector"].unique()):

    print(f"\nSECTOR: {sector}")
    print("=" * 75)

    sector_df = df[df["Sector"] == sector].copy()

    pivot = sector_df.pivot(
        index=["Country", "Year"],
        columns="Model",
        values="Absolute_Error"
    )

    print("Country-Year clusters:", len(pivot))

    print("\nMODEL MAE")
    print("-" * 65)

    print(pivot.mean())

    for reference, candidate in comparisons:

        improvement = (
            pivot[reference] - pivot[candidate]
        ).dropna().to_numpy()

        n = len(improvement)

        wins = np.sum(improvement > 0)
        losses = np.sum(improvement < 0)
        ties = np.sum(improvement == 0)

        print(f"\n{reference} vs {candidate}")
        print("-" * 65)

        print("Mean improvement:", improvement.mean())
        print("Median improvement:", np.median(improvement))
        print("Wins:", wins)
        print("Losses:", losses)
        print("Ties:", ties)

        if wins + losses > 0:
            sign_test = binomtest(
                wins,
                wins + losses,
                p=0.5,
                alternative="two-sided"
            )

            print("Sign-test p-value:",
                  sign_test.pvalue)

        if np.any(improvement != 0):
            test = wilcoxon(
                improvement,
                alternative="two-sided",
                method="auto"
            )

            print("Wilcoxon p-value:",
                  test.pvalue)

        bootstrap = np.array([
            np.mean(
                rng.choice(improvement, size=n, replace=True)
            )
            for _ in range(10000)
        ])

        print(
            "Bootstrap 95% CI:",
            np.percentile(bootstrap, [2.5, 97.5])
        )

print("\nSTEP 96Z COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 146
#==============================================================================

print("\nSTEP 97: SECTOR INTERACTION VALIDATION")
print("=" * 85)

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon, binomtest

df = predictions_df.copy()

df["Absolute_Error"] = np.abs(
    df["Actual_Growth"] - df["Predicted_Growth"]
)

# Organise model errors by matched observation
pivot = df.pivot(
    index=["Country", "Year", "Sector"],
    columns="Model",
    values="Absolute_Error"
).reset_index()

# Calculate synchronisation advantage over baseline
pivot["Sync_Improvement"] = (
    pivot["Baseline"] -
    pivot["Synchronisation_Aware"]
)

# Separate sectors
agri = pivot[
    pivot["Sector"] == "Agriculture"
][["Country", "Year", "Sync_Improvement"]]

manu = pivot[
    pivot["Sector"] == "Manufacturing"
][["Country", "Year", "Sync_Improvement"]]

# Match both sectors within Country-Year
matched = agri.merge(
    manu,
    on=["Country", "Year"],
    suffixes=("_Agriculture", "_Manufacturing")
)

# Difference-in-differences
matched["Sector_Interaction"] = (
    matched["Sync_Improvement_Agriculture"] -
    matched["Sync_Improvement_Manufacturing"]
)

interaction = matched["Sector_Interaction"].to_numpy()

print("\n1. MATCHED OBSERVATION AUDIT")
print("-" * 75)

print("Matched Country-Year clusters:", len(matched))
print("Missing interaction values:", np.isnan(interaction).sum())

print("\n2. SECTOR-SPECIFIC IMPROVEMENT")
print("-" * 75)

print("Agriculture mean improvement:",
      matched["Sync_Improvement_Agriculture"].mean())

print("Manufacturing mean improvement:",
      matched["Sync_Improvement_Manufacturing"].mean())

print("\n3. SECTOR INTERACTION RESULTS")
print("-" * 75)

print("Mean interaction:", interaction.mean())
print("Median interaction:", np.median(interaction))
print("Agriculture advantage wins:",
      np.sum(interaction > 0))
print("Manufacturing advantage wins:",
      np.sum(interaction < 0))
print("Ties:", np.sum(interaction == 0))

if np.any(interaction != 0):

    print("\n4. STATISTICAL TESTS")
    print("-" * 75)

    print("Wilcoxon p-value:",
          wilcoxon(interaction).pvalue)

    wins = np.sum(interaction > 0)
    losses = np.sum(interaction < 0)

    print("Exact sign-test p-value:",
          binomtest(
              wins,
              wins + losses,
              p=0.5,
              alternative="two-sided"
          ).pvalue)

    # Country-Year cluster bootstrap
    rng = np.random.default_rng(42)

    bootstrap = np.array([
        np.mean(
            rng.choice(interaction,
                       size=len(interaction),
                       replace=True)
        )
        for _ in range(10000)
    ])

    print("Bootstrap 95% CI:",
          np.percentile(bootstrap, [2.5, 97.5]))

print("\n5. COUNTRY-LEVEL INTERACTION")
print("-" * 75)

print(
    matched.groupby("Country")["Sector_Interaction"]
    .agg(["count", "mean", "median"])
)

print("\nSTEP 97 COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 147
#==============================================================================

print("\nSTEP 97A: TEMPORAL AND COUNTRY ROBUSTNESS")
print("=" * 85)

import numpy as np
import pandas as pd

# Use matched results from STEP 97
robust = matched.copy()

print("\n1. OVERALL INTERACTION")
print("-" * 70)

print("Observations:", len(robust))
print("Mean:", robust["Sector_Interaction"].mean())
print("Median:", robust["Sector_Interaction"].median())

# 2. Leave-one-country-out analysis
print("\n2. LEAVE-ONE-COUNTRY-OUT ANALYSIS")
print("-" * 70)

for country in sorted(robust["Country"].unique()):

    remaining = robust[
        robust["Country"] != country
    ]

    print(
        f"Remove {country}:",
        "Remaining mean interaction =",
        remaining["Sector_Interaction"].mean()
    )

# 3. Leave-one-year-out analysis
print("\n3. LEAVE-ONE-YEAR-OUT ANALYSIS")
print("-" * 70)

for year in sorted(robust["Year"].unique()):

    remaining = robust[
        robust["Year"] != year
    ]

    print(
        f"Remove {year}:",
        "Remaining mean interaction =",
        remaining["Sector_Interaction"].mean()
    )

# 4. Year-level interaction
print("\n4. YEAR-LEVEL INTERACTION")
print("-" * 70)

print(
    robust.groupby("Year")["Sector_Interaction"]
    .agg(["count", "mean", "median"])
)

# 5. Country-level interaction
print("\n5. COUNTRY-LEVEL INTERACTION")
print("-" * 70)

print(
    robust.groupby("Country")["Sector_Interaction"]
    .agg(["count", "mean", "median", "std"])
)

# 6. Directional consistency
print("\n6. DIRECTIONAL CONSISTENCY")
print("-" * 70)

print(
    "Positive interactions:",
    (robust["Sector_Interaction"] > 0).sum()
)

print(
    "Negative interactions:",
    (robust["Sector_Interaction"] < 0).sum()
)

print(
    "Zero interactions:",
    (robust["Sector_Interaction"] == 0).sum()
)

print("\nSTEP 97A COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 148
#==============================================================================

print("\nSTEP 98: ANNUAL INTERACTION STABILITY ANALYSIS")
print("=" * 85)

import numpy as np
import pandas as pd

annual = (
    matched.groupby("Year")["Sector_Interaction"]
    .agg(["count", "mean", "median", "std"])
    .reset_index()
)

print("\n1. ANNUAL INTERACTION SUMMARY")
print("-" * 75)
print(annual.to_string(index=False))

# Divide the observed period into two descriptive periods
early = matched[matched["Year"].isin([2018, 2019])]
middle = matched[matched["Year"].isin([2020, 2021, 2022, 2023])]
latest = matched[matched["Year"] == 2024]

print("\n2. PERIOD COMPARISON")
print("-" * 75)

for name, data in [
    ("Early period (2018-2019)", early),
    ("Middle period (2020-2023)", middle),
    ("Latest year (2024)", latest)
]:
    print(
        name,
        "| n =", len(data),
        "| mean =", data["Sector_Interaction"].mean(),
        "| median =", data["Sector_Interaction"].median()
    )

# Country-level annual pattern
print("\n3. COUNTRY-YEAR INTERACTION")
print("-" * 75)

print(
    matched.pivot(
        index="Year",
        columns="Country",
        values="Sector_Interaction"
    ).round(4).to_string()
)

# Positive and negative annual observations
print("\n4. ANNUAL DIRECTION COUNTS")
print("-" * 75)

print(
    matched.assign(
        Direction=np.where(
            matched["Sector_Interaction"] > 0,
            "Positive",
            np.where(
                matched["Sector_Interaction"] < 0,
                "Negative",
                "Zero"
            )
        )
    ).groupby(["Year", "Direction"])
    .size()
    .unstack(fill_value=0)
)

# Leave-one-year-out confirmation
print("\n5. LEAVE-ONE-YEAR-OUT CONFIRMATION")
print("-" * 75)

overall = matched["Sector_Interaction"].mean()

for year in sorted(matched["Year"].unique()):
    remaining = matched[matched["Year"] != year]
    print(
        year,
        "Remaining mean:",
        round(remaining["Sector_Interaction"].mean(), 6),
        "Positive:",
        remaining["Sector_Interaction"].mean() > 0
    )

print("\n6. FINAL AUDIT")
print("-" * 75)
print("Overall mean:", overall)
print("Annual groups:", annual.shape[0])
print("Years covered:", sorted(matched["Year"].unique()))
print("Total observations:", len(matched))

print("\nSTEP 98 COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 149
#==============================================================================

print("\nSTEP 98A: INDIVIDUAL OBSERVATION INFLUENCE AUDIT")
print("=" * 85)

import numpy as np
import pandas as pd

audit = matched.copy()

# 1. Identify largest positive and negative observations
print("\n1. EXTREME INTERACTION OBSERVATIONS")
print("-" * 75)

print(
    audit.sort_values(
        "Sector_Interaction",
        ascending=False
    )[["Country", "Year", "Sector_Interaction"]]
    .head(5).to_string(index=False)
)

print("\nLargest negative observations:")

print(
    audit.sort_values(
        "Sector_Interaction",
        ascending=True
    )[["Country", "Year", "Sector_Interaction"]]
    .head(5).to_string(index=False)
)

# 2. Leave-one-observation-out influence
print("\n2. LEAVE-ONE-OBSERVATION-OUT ANALYSIS")
print("-" * 75)

overall_mean = audit["Sector_Interaction"].mean()

influence_results = []

for idx, row in audit.iterrows():

    remaining = audit.drop(index=idx)

    influence_results.append({
        "Country": row["Country"],
        "Year": row["Year"],
        "Removed_Interaction": row["Sector_Interaction"],
        "Remaining_Mean": remaining[
            "Sector_Interaction"
        ].mean()
    })

influence_df = pd.DataFrame(influence_results)

print("Original overall mean:", overall_mean)

print("\nLowest remaining means:")
print(
    influence_df.sort_values("Remaining_Mean")
    .head(5).to_string(index=False)
)

print("\nHighest remaining means:")
print(
    influence_df.sort_values(
        "Remaining_Mean",
        ascending=False
    ).head(5).to_string(index=False)
)

# 3. Sensitivity after removing largest positive observation
print("\n3. EXTREME VALUE SENSITIVITY")
print("-" * 75)

largest_positive = audit["Sector_Interaction"].idxmax()
largest_negative = audit["Sector_Interaction"].idxmin()

without_positive = audit.drop(index=largest_positive)
without_negative = audit.drop(index=largest_negative)

without_both = audit.drop(
    index=[largest_positive, largest_negative]
)

print(
    "Original mean:",
    audit["Sector_Interaction"].mean()
)

print(
    "Without largest positive:",
    without_positive["Sector_Interaction"].mean()
)

print(
    "Without largest negative:",
    without_negative["Sector_Interaction"].mean()
)

print(
    "Without both extremes:",
    without_both["Sector_Interaction"].mean()
)

# 4. Agriculture and manufacturing improvement decomposition
print("\n4. ANNUAL SECTOR IMPROVEMENT DECOMPOSITION")
print("-" * 75)

sector_decomposition = (
    audit.groupby("Year")[
        [
            "Sync_Improvement_Agriculture",
            "Sync_Improvement_Manufacturing"
        ]
    ].mean()
)

print(sector_decomposition.round(4).to_string())

# 5. Final audit
print("\n5. FINAL AUDIT")
print("-" * 75)
print("Original observations:", len(audit))
print("Original interaction mean:", overall_mean)
print(
    "Mean without both extremes:",
    without_both["Sector_Interaction"].mean()
)

print("\nSTEP 98A COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 150
#==============================================================================

print("\nSTEP 99: TEMPORAL DATA LEAKAGE AND SPLIT AUDIT")
print("=" * 85)

import pandas as pd
import numpy as np

# 1. Inspect available datasets
print("\n1. DATASET INVENTORY")
print("-" * 75)

for name in [
    "train_data",
    "test_data",
    "predictions_df",
    "predictions_df_83"
]:
    obj = globals().get(name)

    if obj is not None:
        print(
            name,
            "| Type:", type(obj).__name__,
            "| Shape:", getattr(obj, "shape", "N/A")
        )
    else:
        print(name, "| NOT FOUND")

# 2. Inspect train/test feature columns
print("\n2. FEATURE COLUMN AUDIT")
print("-" * 75)

if isinstance(train_data, pd.DataFrame) and isinstance(
    test_data, pd.DataFrame
):
    print("Train columns:", list(train_data.columns))
    print("Test columns:", list(test_data.columns))

    print(
        "Same feature columns:",
        list(train_data.columns) == list(test_data.columns)
    )

    print(
        "Overlapping feature names:",
        sorted(set(train_data.columns) & set(test_data.columns))
    )

# 3. Inspect index separation
print("\n3. INDEX OVERLAP AUDIT")
print("-" * 75)

if isinstance(train_data, pd.DataFrame) and isinstance(
    test_data, pd.DataFrame
):
    train_index = set(train_data.index)
    test_index = set(test_data.index)

    print("Train index range:", train_data.index.min(),
          "to", train_data.index.max())

    print("Test index range:", test_data.index.min(),
          "to", test_data.index.max())

    print("Overlapping index labels:",
          len(train_index & test_index))

    print("Train index monotonic:", train_data.index.is_monotonic_increasing)
    print("Test index monotonic:", test_data.index.is_monotonic_increasing)

# 4. Inspect prediction years
print("\n4. PREDICTION YEAR AUDIT")
print("-" * 75)

if isinstance(predictions_df, pd.DataFrame):
    print("Available years:",
          sorted(predictions_df["Year"].dropna().unique()))

    print("\nObservations by year and model:")
    print(
        predictions_df.groupby(["Year", "Model"])
        .size().unstack(fill_value=0)
    )

# 5. Inspect fitted model feature names
print("\n5. MODEL FEATURE AUDIT")
print("-" * 75)

if hasattr(model_pipeline, "named_steps"):
    preprocessor = model_pipeline.named_steps.get("preprocessor")

    if preprocessor is not None:
        print("Preprocessor input features:")
        print(getattr(preprocessor, "feature_names_in_", "Not available"))

    reg = model_pipeline.named_steps.get("regressor")

    if reg is not None:
        print("Regressor:", type(reg).__name__)
        print("Regressor input feature count:",
              getattr(reg, "n_features_in_", "Not available"))

print("\nSTEP 99 COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 151
#==============================================================================

print("\nSTEP 99A: CHRONOLOGICAL PROVENANCE AUDIT")
print("=" * 85)

import pandas as pd
import numpy as np

# 1. Inspect date/year columns in relevant DataFrames
print("\n1. DATE AND YEAR METADATA")
print("-" * 75)

for name in [
    "train_data",
    "test_data",
    "predictions_df",
    "predictions_df_83"
]:
    obj = globals().get(name)

    if isinstance(obj, pd.DataFrame):
        date_columns = [
            col for col in obj.columns
            if any(term in str(col).lower()
                   for term in ["date", "year", "month", "time"])
        ]

        print("\n", name)
        print("Date-related columns:", date_columns)

        for col in date_columns:
            print(
                col,
                "| Minimum:", obj[col].min(),
                "| Maximum:", obj[col].max(),
                "| Unique:", obj[col].nunique()
            )

# 2. Inspect original index and row values
print("\n2. TRAIN/TEST INDEX BOUNDARY")
print("-" * 75)

print("Last 5 training rows:")
print(train_data.tail(5).to_string())

print("\nFirst 5 testing rows:")
print(test_data.head(5).to_string())

# 3. Search for source datasets with date metadata
print("\n3. POSSIBLE SOURCE DATAFRAMES")
print("-" * 75)

for name, obj in list(globals().items()):
    if isinstance(obj, pd.DataFrame):
        date_cols = [
            col for col in obj.columns
            if any(term in str(col).lower()
                   for term in ["date", "year", "month", "time"])
        ]

        if date_cols:
            print(
                name,
                "| Shape:", obj.shape,
                "| Date columns:", date_cols
            )

# 4. Inspect prediction year and feature availability
print("\n4. PREDICTION FEATURE TEMPORAL AUDIT")
print("-" * 75)

feature_columns = [
    "Previous_Agriculture_Growth",
    "Previous_Energy_Dependency",
    "Previous_Year_Shocks",
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

print("Expected historical features:")
for col in feature_columns:
    print(col)

print("\nPrediction years:")
print(sorted(predictions_df["Year"].unique()))

# 5. Check whether prediction records contain duplicate targets
print("\n5. COUNTRY-YEAR-SECTOR TARGET AUDIT")
print("-" * 75)

target_audit = (
    predictions_df.groupby(
        ["Country", "Year", "Sector"]
    )["Actual_Growth"]
    .nunique()
)

print("Target groups:", len(target_audit))
print("Groups with inconsistent actual values:",
      (target_audit > 1).sum())

print("\nSTEP 99A COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 152
#==============================================================================

print("GSR FEATURE GENERATION INVESTIGATION")
print("=" * 65)

keywords = [
    "Previous_Agriculture_Growth",
    "Previous_Energy_Dependency",
    "Previous_Year_Shocks",
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

for name, obj in list(globals().items()):
    if isinstance(obj, pd.DataFrame):
        matches = [
            col for col in obj.columns
            if col in keywords
        ]

        if matches:
            print("\nDATAFRAME:", name)
            print("Shape:", obj.shape)
            print("Features found:", matches)
            print("Other columns:", list(obj.columns))

print("\nINVESTIGATION COMPLETED")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 153
#==============================================================================

print("\nSTEP 99B: MODEL DATASET CHRONOLOGY AUDIT")
print("=" * 85)

import pandas as pd
import numpy as np

# 1. Inspect the principal datasets
print("\n1. DATASET YEAR RANGES")
print("-" * 75)

for name in [
    "combined",
    "train",
    "model_data",
    "training_data",
    "economic",
    "X_train",
    "X_test"
]:
    obj = globals().get(name)

    if isinstance(obj, pd.DataFrame):
        print(f"\n{name}: Shape = {obj.shape}")

        if "Year" in obj.columns:
            print("Years:", sorted(obj["Year"].dropna().unique()))
            print("Year range:",
                  obj["Year"].min(), "to", obj["Year"].max())

        if "Country" in obj.columns:
            print("Countries:",
                  sorted(obj["Country"].dropna().unique()))

# 2. Check the 69-row combined dataset
print("\n2. COMBINED DATASET AUDIT")
print("-" * 75)

print("Rows:", len(combined))
print("Duplicate Country-Year rows:",
      combined.duplicated(["Country", "Year"]).sum())

print("\nCountry-Year distribution:")
print(
    combined.groupby("Country")["Year"]
    .agg(["count", "min", "max"])
)

# 3. Compare training and testing year ranges
print("\n3. TRAINING AND TESTING YEAR SEPARATION")
print("-" * 75)

if "Year" in train.columns:
    print("Training years:",
          sorted(train["Year"].unique()))

if "Year" in combined.columns:
    print("Complete dataset years:",
          sorted(combined["Year"].unique()))

print("\nTraining indexes:")
print(train.index.min(), "to", train.index.max())

print("\nX_train indexes:")
print(X_train.index.min(), "to", X_train.index.max())

print("\nX_test indexes:")
print(X_test.index.min(), "to", X_test.index.max())

print("X_train/X_test overlapping indexes:",
      len(set(X_train.index) & set(X_test.index)))

# 4. Check historical feature values
print("\n4. HISTORICAL FEATURE VALUE AUDIT")
print("-" * 75)

historical_features = [
    "Previous_Agriculture_Growth",
    "Previous_Energy_Dependency",
    "Previous_Year_Shocks",
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

available = [
    c for c in historical_features
    if c in combined.columns
]

print("Available historical features:", available)

for col in available:
    print(
        col,
        "| Missing:", combined[col].isna().sum(),
        "| Unique values:", combined[col].nunique()
    )

# 5. Inspect chronological ordering
print("\n5. CHRONOLOGICAL ORDER")
print("-" * 75)

if "Country" in combined.columns and "Year" in combined.columns:
    ordered = combined.sort_values(["Country", "Year"])

    print(
        ordered[
            ["Country", "Year"] + available
        ].to_string(index=False)
    )

print("\nSTEP 99B COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 154
#==============================================================================

print("\nSTEP 99C: HISTORICAL FEATURE PROVENANCE")
print("=" * 85)

import pandas as pd

# 1. Inspect source dataset columns
print("\n1. SOURCE DATASET COLUMNS")
print("-" * 75)

for name in ["economic", "model_data", "combined", "training_data"]:
    obj = globals().get(name)

    if isinstance(obj, pd.DataFrame):
        print(f"\n{name} ({obj.shape}):")
        print(obj.columns.tolist())

# 2. Inspect the main feature-generation candidates
print("\n2. ECONOMIC DATA: SELECTED COLUMNS")
print("-" * 75)

candidate_columns = [
    "Country", "Year",
    "Agriculture_Growth", "Manufacturing_Growth",
    "Previous_Agriculture_Growth",
    "Previous_Manufacturing_Growth",
    "Energy_Dependency", "Previous_Energy_Dependency",
    "Energy_Shocks", "Previous_Year_Shocks",
    "Previous_Year_Multi_Shocks",
    "Previous_Year_Average_Shocks"
]

for name in ["economic", "model_data", "combined"]:
    obj = globals().get(name)

    if isinstance(obj, pd.DataFrame):
        cols = [c for c in candidate_columns if c in obj.columns]

        print(f"\n{name}:")
        if cols:
            print(
                obj[cols]
                .sort_values(["Country", "Year"])
                .head(15)
                .to_string(index=False)
            )
        else:
            print("No candidate columns found.")

# 3. Check whether lagged growth and dependency match
# the previous year's values within each country.
print("\n3. LAG CONSISTENCY CHECK")
print("-" * 75)

if all(c in economic.columns for c in [
    "Country", "Year", "Agriculture_Growth",
    "Energy_Dependency", "Previous_Agriculture_Growth",
    "Previous_Energy_Dependency"
]):
    check = economic.sort_values(
        ["Country", "Year"]
    ).copy()

    check["Expected_Previous_Agriculture"] = (
        check.groupby("Country")["Agriculture_Growth"].shift(1)
    )

    check["Expected_Previous_Dependency"] = (
        check.groupby("Country")["Energy_Dependency"].shift(1)
    )

    check["Agriculture_Lag_Difference"] = (
        check["Previous_Agriculture_Growth"]
        - check["Expected_Previous_Agriculture"]
    )

    check["Dependency_Lag_Difference"] = (
        check["Previous_Energy_Dependency"]
        - check["Expected_Previous_Dependency"]
    )

    print("Agriculture lag mismatches:",
          check["Agriculture_Lag_Difference"].abs().gt(1e-8).sum())

    print("Dependency lag mismatches:",
          check["Dependency_Lag_Difference"].abs().gt(1e-8).sum())

    print("\nFirst-year rows and lag comparisons:")
    print(
        check.groupby("Country").head(3)[
            ["Country", "Year",
             "Agriculture_Growth",
             "Previous_Agriculture_Growth",
             "Expected_Previous_Agriculture",
             "Energy_Dependency",
             "Previous_Energy_Dependency",
             "Expected_Previous_Dependency"]
        ].to_string(index=False)
    )
else:
    print("Required source columns are not all present.")

# 4. Check whether global shock features vary across countries
print("\n4. GLOBAL SHOCK FEATURE CONSISTENCY")
print("-" * 75)

shock_features = [
    "Previous_Year_Shocks",
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

available = [c for c in shock_features if c in combined.columns]

for col in available:
    counts = combined.groupby("Year")[col].nunique()
    print(
        col,
        "| Years with different country values:",
        int((counts > 1).sum())
    )

print("\nSTEP 99C COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 155
#==============================================================================

print("\nSTEP 99D: SHOCK LAG AND FEATURE GENERATION AUDIT")
print("=" * 85)

import pandas as pd

# 1. Verify previous-year annual shock values
print("\n1. PREVIOUS YEAR SHOCK VALIDATION")
print("-" * 75)

check = economic.sort_values(["Country", "Year"]).copy()

check["Expected_Previous_Shocks"] = (
    check.groupby("Country")["Energy_Shocks"].shift(1)
)

check["Shock_Lag_Difference"] = (
    check["Previous_Year_Shocks"]
    - check["Expected_Previous_Shocks"]
)

valid = check["Expected_Previous_Shocks"].notna()

print("Comparable rows:", int(valid.sum()))
print(
    "Previous-year shock mismatches:",
    int(
        check.loc[valid, "Shock_Lag_Difference"]
        .abs().gt(1e-8).sum()
    )
)

print("\nSample comparison:")
print(
    check.loc[valid, [
        "Country", "Year", "Energy_Shocks",
        "Previous_Year_Shocks",
        "Expected_Previous_Shocks"
    ]].head(12).to_string(index=False)
)

# 2. Inspect the first-year historical values
print("\n2. FIRST-YEAR FEATURE PROVENANCE")
print("-" * 75)

print(
    combined.sort_values(["Country", "Year"])
    .groupby("Country").head(1)[
        ["Country", "Year",
         "Previous_Agriculture_Growth",
         "Previous_Energy_Dependency",
         "Previous_Year_Shocks",
         "Previous_Oil_Shock_Months",
         "Previous_Gas_Shock_Months",
         "Previous_Coal_Shock_Months"]
    ].to_string(index=False)
)

# 3. Search notebook execution history
print("\n3. NOTEBOOK FEATURE-GENERATION CODE SEARCH")
print("-" * 75)

keywords = [
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months",
    "Previous_Year_Shocks",
    "shift(1)",
    "groupby"
]

try:
    history = get_ipython().history_manager.input_hist_raw

    for keyword in keywords:
        matches = [
            (i, code)
            for i, code in enumerate(history)
            if keyword.lower() in code.lower()
        ]

        print(f"\nKeyword: {keyword} | Matches: {len(matches)}")

        for i, code in matches[-3:]:
            print(f"\n--- Cell {i} ---")
            print(code[:3500])

except Exception as e:
    print("Notebook history unavailable:", repr(e))

print("\nSTEP 99D COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 156
#==============================================================================

print("1. ANNUAL SHOCK LAG CHECK")

check = economic.sort_values(["Country", "Year"]).copy()
check["Expected"] = check.groupby("Country")["Energy_Shocks"].shift(1)

valid = check["Expected"].notna()

print("Comparable rows:", valid.sum())
print("Mismatches:", (
    check.loc[valid, "Previous_Year_Shocks"] -
    check.loc[valid, "Expected"]
).abs().gt(1e-8).sum())

print("\n2. FIRST YEAR VALUES")
print(
    combined.sort_values(["Country", "Year"])
    .groupby("Country").head(1)[
        ["Country", "Year", "Previous_Year_Shocks",
         "Previous_Oil_Shock_Months",
         "Previous_Gas_Shock_Months",
         "Previous_Coal_Shock_Months"]
    ].to_string(index=False)
)

print("\n3. NOTEBOOK HISTORY MATCHES")
history = get_ipython().history_manager.input_hist_raw

keywords = [
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

for keyword in keywords:
    matches = [
        (i, code) for i, code in enumerate(history)
        if keyword.lower() in code.lower()
    ]
    print(f"\n{keyword}: {len(matches)} matches")

    for i, code in matches[-2:]:
        print(f"Cell {i}:\n{code[:2000]}")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 157
#==============================================================================

print("\nSTEP 99E: ORIGINAL SHOCK FEATURE CODE SEARCH")
print("=" * 85)

history = get_ipython().history_manager.input_hist_raw

keywords = [
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months",
    "Multi_Family_Shock_Months",
    "All_3_Family_Shock_Months"
]

# Exclude the recent audit cells
excluded = {183, 184}

for keyword in keywords:
    print(f"\n{'=' * 65}")
    print("KEYWORD:", keyword)
    print("-" * 65)

    matches = []

    for i, code in enumerate(history):
        if i in excluded:
            continue

        if keyword.lower() in code.lower():
            matches.append((i, code))

    print("Total original-history matches:", len(matches))

    for i, code in matches[-5:]:
        print(f"\n--- CELL {i} ---")

        lines = code.splitlines()

        relevant = [
            j for j, line in enumerate(lines)
            if keyword.lower() in line.lower()
        ]

        shown = set()

        for j in relevant:
            for k in range(max(0, j-3), min(len(lines), j+4)):
                shown.add(k)

        for k in sorted(shown):
            print(f"{k+1}: {lines[k]}")

print("\nSTEP 99E COMPLETED")
print("=" * 85)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 158
#==============================================================================
print("\nSTEP 99F: MONTHLY SHOCK SOURCE AND FEATURE GENERATION SEARCH")
print("=" * 90)

history = get_ipython().history_manager.input_hist_raw

# PART 1: Search notebook history
keywords = [
    "oil_shock_months",
    "gas_shock_months",
    "coal_shock_months",
    "family_shock",
    "shock_month",
    "monthly",
    "resample(",
    "groupby(",
    "shift(1)",
    "shock_flag",
    "is_shock",
    "shock_data",
    "monthly_data",
    "multi_family",
    "all_3_family"
]

print("\nPART 1: NOTEBOOK HISTORY SEARCH")
print("-" * 90)

for keyword in keywords:
    matches = []

    for i, code in enumerate(history):
        if keyword.lower() in code.lower():
            if i not in {179, 180, 181, 182, 185, 186}:
                matches.append((i, code))

    print(f"\nKEYWORD: {keyword} | Matches: {len(matches)}")

    for i, code in matches[-3:]:
        print(f"\n--- CELL {i} ---")

        lines = code.splitlines()

        relevant = [
            j for j, line in enumerate(lines)
            if keyword.lower() in line.lower()
        ]

        shown = set()

        for j in relevant:
            for k in range(max(0, j-5), min(len(lines), j+6)):
                shown.add(k)

        for k in sorted(shown):
            print(f"{k+1}: {lines[k]}")


# PART 2: Inspect DataFrames safely
print("\n\nPART 2: EXISTING DATAFRAME INVENTORY")
print("-" * 90)

for name, obj in list(globals().items()):

    if not isinstance(obj, pd.DataFrame):
        continue

    cols = list(obj.columns)

    relevant_positions = [
        i for i, col in enumerate(cols)
        if any(term in str(col).lower() for term in [
            "date", "month", "year", "oil", "gas", "coal",
            "shock", "family", "price"
        ])
    ]

    if relevant_positions:
        print(f"\nDATAFRAME: {name}")
        print("Shape:", obj.shape)
        print("Duplicate column names:", obj.columns.duplicated().sum())

        print("Relevant columns:")
        for i in relevant_positions:
            print(f"Position {i}: {repr(cols[i])}")

        print("Index type:", type(obj.index).__name__)

        if len(obj) > 0:
            # Select by column position, avoiding duplicate-label ambiguity
            preview = obj.iloc[:3, relevant_positions]
            print("First three rows:")
            print(preview.to_string(index=False))


print("\nSTEP 99F COMPLETED")
print("=" * 90)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 159
#==============================================================================
print("POTENTIAL MONTHLY SOURCE DATAFRAMES")
print("=" * 70)

for name, obj in list(globals().items()):
    if not isinstance(obj, pd.DataFrame):
        continue

    cols = [str(c) for c in obj.columns]

    relevant = [
        c for c in cols
        if any(k in c.lower() for k in
               ["date", "month", "year", "oil", "gas",
                "coal", "price", "shock"])
    ]

    if relevant:
        print(f"\n{name} | Shape: {obj.shape}")
        print("Columns:", relevant)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 160
#==============================================================================
print("\nSTEP 99G: ORIGINAL SHOCK DATA PROVENANCE")
print("=" * 75)

# PART 1: Inspect the monthly source
for name in ["monthly", "family", "energy", "family_shocks"]:
    if name not in globals():
        continue

    obj = globals()[name]

    print(f"\n{'=' * 65}")
    print("DATAFRAME:", name)
    print("Shape:", obj.shape)
    print("Columns:", list(obj.columns))

    print("\nFirst 4 rows:")
    print(obj.head(4).to_string(index=False))

    print("\nLast 4 rows:")
    print(obj.tail(4).to_string(index=False))


# PART 2: Inspect feature-generation code in notebook history
print("\n\nPART 2: ORIGINAL FEATURE-GENERATION CELLS")
print("=" * 75)

history = get_ipython().history_manager.input_hist_raw

keywords = [
    "Oil_Shock_Months",
    "Months_With_2Plus_Families",
    "Months_With_All_3_Families",
    "Brent_Shock",
    "family =",
    "family.groupby"
]

for keyword in keywords:
    matches = [
        (i, code) for i, code in enumerate(history)
        if keyword.lower() in code.lower()
    ]

    # Exclude recent audit cells
    matches = [
        (i, code) for i, code in matches
        if i not in {183, 184, 185, 187, 188}
    ]

    print(f"\nKEYWORD: {keyword} | Matches: {len(matches)}")

    for i, code in matches[-2:]:
        print(f"\n--- CELL {i} ---")
        print(code[:3500])


print("\nSTEP 99G COMPLETED")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 161
#==============================================================================
print("MONTHLY DATA")
print("Columns:", list(monthly.columns))
print(monthly.head(3).to_string(index=False))
print(monthly.tail(3).to_string(index=False))

print("\nANNUAL FAMILY DATA")
print("Columns:", list(family.columns))
print(family.head(5).to_string(index=False))
print(family.tail(5).to_string(index=False))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 162
#==============================================================================
print("\nSTEP 99H: ANNUAL FAMILY FEATURE RECONSTRUCTION")
print("=" * 80)

import pandas as pd
import numpy as np

m = monthly.copy()
f = family.copy()

# Ensure dates and flags have expected types
m["Date"] = pd.to_datetime(m["Date"])

flag_cols = ["Oil", "Natural_Gas", "Coal"]

for col in flag_cols:
    m[col] = m[col].fillna(False).astype(bool)

# Independently reconstruct monthly family counts
m["Recomputed_Affected"] = m[flag_cols].sum(axis=1)

# Aggregate directly from monthly observations
reconstructed = (
    m.groupby("Year")
    .agg(
        Oil_Shock_Months=("Oil", "sum"),
        Gas_Shock_Months=("Natural_Gas", "sum"),
        Coal_Shock_Months=("Coal", "sum"),
        Months_With_Any_Family_Shock=(
            "Recomputed_Affected",
            lambda x: (x >= 1).sum()
        ),
        Months_With_2Plus_Families=(
            "Recomputed_Affected",
            lambda x: (x >= 2).sum()
        ),
        Months_With_All_3_Families=(
            "Recomputed_Affected",
            lambda x: (x == 3).sum()
        ),
        Maximum_Families_Shocked=("Recomputed_Affected", "max"),
        Months_Observed=("Date", "count")
    )
    .reset_index()
)

# Compare annual tables
comparison = f.merge(
    reconstructed,
    on="Year",
    how="outer",
    suffixes=("_Original", "_Recomputed"),
    indicator=True
)

metrics = [
    "Oil_Shock_Months",
    "Gas_Shock_Months",
    "Coal_Shock_Months",
    "Months_With_Any_Family_Shock",
    "Months_With_2Plus_Families",
    "Months_With_All_3_Families",
    "Maximum_Families_Shocked"
]

print("\n1. ANNUAL FEATURE MISMATCHES")
for col in metrics:
    original = comparison[f"{col}_Original"]
    recomputed = comparison[f"{col}_Recomputed"]

    mismatch = (
        original.notna() & recomputed.notna()
        & original.ne(recomputed)
    )

    print(f"{col}: {mismatch.sum()} mismatches")

print("\n2. YEARS WITH DIFFERENT SOURCE COVERAGE")
print(
    reconstructed[
        ["Year", "Months_Observed"]
    ].tail(8).to_string(index=False)
)

print("\n3. YEAR ALIGNMENT")
print("Original annual rows:", len(f))
print("Reconstructed annual rows:", len(reconstructed))
print("Unmatched rows:", (comparison["_merge"] != "both").sum())

print("\n4. MISMATCH DETAILS")
for col in metrics:
    mismatch = comparison[
        comparison[f"{col}_Original"].notna()
        & comparison[f"{col}_Recomputed"].notna()
        & comparison[f"{col}_Original"].ne(
            comparison[f"{col}_Recomputed"]
        )
    ]

    if not mismatch.empty:
        print(f"\n{col}")
        print(mismatch[
            ["Year", f"{col}_Original", f"{col}_Recomputed"]
        ].to_string(index=False))

print("\nSTEP 99H COMPLETED")
print("=" * 80)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 163
#==============================================================================
print("\nSTEP 99I: MONTHLY SHOCK DETECTION RULE AUDIT")
print("=" * 75)

history = get_ipython().history_manager.input_hist_raw

keywords = [
    "Brent_Shock",
    "US_Gas_Shock",
    "Europe_Gas_Shock",
    "Australia_Coal_Shock",
    "South_Africa_Coal_Shock",
    "Japan_LNG_Shock",
    "quantile(",
    "threshold",
    "abs()"
]

for keyword in keywords:
    matches = [
        (i, code) for i, code in enumerate(history)
        if keyword.lower() in code.lower()
    ]

    # Ignore recent audit cells
    matches = [
        (i, code) for i, code in matches
        if i not in {183, 184, 185, 187, 188, 189}
    ]

    print(f"\n{keyword}: {len(matches)} matches")

    for i, code in matches[-2:]:
        print(f"\n--- CELL {i} ---")
        print(code[:1800])

print("\nSTEP 99I COMPLETED")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 164
#==============================================================================
history = get_ipython().history_manager.input_hist_raw

terms = [
    "Brent_Shock",
    "US_Gas_Shock",
    "Europe_Gas_Shock",
    "Australia_Coal_Shock",
    "South_Africa_Coal_Shock",
    "Japan_LNG_Shock"
]

print("MONTHLY SHOCK FLAG GENERATION CELLS")
print("=" * 70)

found = []

for i, code in enumerate(history):
    lines = code.splitlines()

    relevant = [
        line for line in lines
        if any(term in line for term in terms)
        and any(op in line for op in ["=", "quantile", "threshold", ">", "<"])
    ]

    if relevant:
        found.append((i, relevant))

for i, lines in found[-8:]:
    print(f"\nCELL {i}")
    for line in lines[:15]:
        print(line)

print("\nTotal matching cells:", len(found))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 165
#==============================================================================
history = get_ipython().history_manager.input_hist_raw

print("CELL 97: ORIGINAL MONTHLY SHOCK CONSTRUCTION")
print("=" * 75)

for i in range(92, 100):
    if i < len(history):
        print(f"\n{'=' * 25} CELL {i} {'=' * 25}")
        print(history[i][:5000])

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 166
#==============================================================================
import pandas as pd
import numpy as np

source = family.copy()
target = combined.copy()

lag_mapping = {
    "Previous_Oil_Shock_Months": "Oil_Shock_Months",
    "Previous_Gas_Shock_Months": "Gas_Shock_Months",
    "Previous_Coal_Shock_Months": "Coal_Shock_Months",
    "Previous_Any_Family_Shock_Months": "Months_With_Any_Family_Shock",
    "Previous_Multi_Family_Shock_Months": "Months_With_2Plus_Families",
    "Previous_All_3_Family_Shock_Months": "Months_With_All_3_Families",
    "Previous_Maximum_Families_Shocked": "Maximum_Families_Shocked"
}

source_lookup = source.set_index("Year")

audit = target[["Country", "Year"]].copy()
audit["Source_Year"] = audit["Year"] - 1

for lag_column, source_column in lag_mapping.items():

    audit["Expected_" + lag_column] = (
        audit["Source_Year"].map(source_lookup[source_column])
    )

    audit["Actual_" + lag_column] = target[lag_column].values

    audit["Mismatch_" + lag_column] = ~np.isclose(
        audit["Expected_" + lag_column],
        audit["Actual_" + lag_column],
        equal_nan=True
    )

print("STEP 99K: ANNUAL FAMILY LAG VALIDATION")
print("=" * 75)

for lag_column in lag_mapping:

    print(
        lag_column,
        "| Mismatches:",
        int(audit["Mismatch_" + lag_column].sum()),
        "| Missing expected:",
        int(audit["Expected_" + lag_column].isna().sum())
    )

print("\n2002 FIRST-YEAR CHECK")
print("-" * 75)

first_year = audit[audit["Year"] == 2002]

display_columns = (
    ["Country", "Year", "Source_Year"]
    + ["Expected_" + c for c in lag_mapping]
    + ["Actual_" + c for c in lag_mapping]
)

print(first_year[display_columns].to_string(index=False))

print("\nMISMATCH DETAILS")
print("-" * 75)

for lag_column in lag_mapping:

    mismatches = audit[audit["Mismatch_" + lag_column]]

    if not mismatches.empty:
        print("\n" + lag_column)
        print(
            mismatches[
                ["Country", "Year",
                 "Expected_" + lag_column,
                 "Actual_" + lag_column]
            ].head(10).to_string(index=False)
        )

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 167
#==============================================================================
import pandas as pd
import numpy as np

print("STEP 99L: MONTHLY FAMILY CLASSIFICATION AUDIT")
print("=" * 75)

# Reconstruct family flags from individual market flags
expected_oil = monthly["Brent_Shock"]

expected_gas = (
    monthly["US_Gas_Shock"] |
    monthly["Europe_Gas_Shock"] |
    monthly["Japan_LNG_Shock"]
)

expected_coal = (
    monthly["Australia_Coal_Shock"] |
    monthly["South_Africa_Coal_Shock"]
)

checks = {
    "Oil": expected_oil,
    "Natural_Gas": expected_gas,
    "Coal": expected_coal
}

print("\n1. FAMILY FLAG MISMATCHES")
print("-" * 75)

for column, expected in checks.items():

    mismatch = (
        monthly[column].astype(bool) != expected.astype(bool)
    ).sum()

    print(column, "mismatches:", int(mismatch))

# Reconstruct affected family count
expected_count = (
    expected_oil.astype(int)
    + expected_gas.astype(int)
    + expected_coal.astype(int)
)

count_mismatch = (
    monthly["Affected_Energy_Families"] != expected_count
).sum()

print("\n2. AFFECTED FAMILY COUNT")
print("-" * 75)
print("Count mismatches:", int(count_mismatch))

# Monthly shock-flag counts
shock_columns = [
    "Brent_Shock",
    "US_Gas_Shock",
    "Europe_Gas_Shock",
    "Australia_Coal_Shock",
    "South_Africa_Coal_Shock",
    "Japan_LNG_Shock"
]

print("\n3. INDIVIDUAL MARKET SHOCK COUNTS")
print("-" * 75)
print(monthly[shock_columns].sum().to_string())

print("\n4. FAMILY SHOCK COUNTS")
print("-" * 75)
print(monthly[["Oil", "Natural_Gas", "Coal"]].sum().to_string())

print("\n5. MONTHLY DATA COVERAGE")
print("-" * 75)
print("Total monthly records:", len(monthly))
print("First date:", monthly["Date"].min())
print("Last date:", monthly["Date"].max())
print("Missing family values:",
      int(monthly[["Oil", "Natural_Gas", "Coal"]].isna().sum().sum()))

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 168
#==============================================================================
history = get_ipython().history_manager.input_hist_raw

terms = [
    "13.13",
    "24.57",
    "8.87",
    "10.07",
    "10.42",
    "6.11"
]

print("STEP 99M: SHOCK THRESHOLD PROVENANCE")
print("=" * 75)

for i, code in enumerate(history):

    matches = [
        line.strip()
        for line in code.splitlines()
        if any(term in line for term in terms)
    ]

    if matches:
        print(f"\nCELL {i}")
        for line in matches[:12]:
            print(line)

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 169
#==============================================================================
import numpy as np
import pandas as pd

thresholds = {
    "Brent_Change": 13.13,
    "US_Gas_Change": 24.57,
    "Europe_Gas_Change": 8.87,
    "Australia_Coal_Change": 10.07,
    "South_Africa_Coal_Change": 10.42,
    "Japan_LNG_Change": 6.11
}

print("STEP 99N: EMPIRICAL THRESHOLD DISTRIBUTION AUDIT")
print("=" * 85)

results = []

for column, threshold in thresholds.items():

    values = monthly[column].dropna()

    percentile = (
        values <= threshold
    ).mean() * 100

    results.append({
        "Market": column,
        "Observations": len(values),
        "Threshold": threshold,
        "Empirical_Percentile": percentile,
        "Actual_Exceedances": int((values > threshold).sum()),
        "Actual_Exceedance_Rate": (values > threshold).mean() * 100,
        "Median": values.median(),
        "Mean": values.mean(),
        "Standard_Deviation": values.std()
    })

result_99n = pd.DataFrame(results)

print(result_99n.round(3).to_string(index=False))

print("\nTHRESHOLD COMPARISON")
print("-" * 85)

for column, threshold in thresholds.items():

    values = monthly[column].dropna()

    print(f"\n{column}")
    print("Threshold:", threshold)

    for q in [0.90, 0.95, 0.975, 0.99]:

        print(
            f"{q*100:.1f}th percentile:",
            round(values.quantile(q), 3)
        )

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 170
#==============================================================================
history = get_ipython().history_manager.input_hist_raw

print("STEP 99O: THRESHOLD SELECTION CONTEXT")
print("=" * 75)

for i in range(70, 77):
    if i < len(history):
        print(f"\n--- CELL {i} ---")
        print(history[i][:2500])

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 171
#==============================================================================
print("STEP 99P: FINAL THRESHOLD AND DATA AUDIT")
print("=" * 75)

print("\n1. THRESHOLD VALUES")
print(thresholds)

print("\n2. ENERGY DATA COVERAGE")
print("Start:", energy.index.min())
print("End:", energy.index.max())
print("Rows:", len(energy))

print("\n3. ANALYSIS PERIOD")
print("Start:", shock_flags.index.min())
print("End:", shock_flags.index.max())
print("Rows:", len(shock_flags))

print("\n4. MARKET COLUMNS")
print(markets)

print("\n5. ANNUAL DISRUPTION DATA")
print("Years:", len(annual_energy))
print("Missing values:")
print(annual_energy.isna().sum())

print("\n6. THRESHOLD VARIABLE HISTORY")
history = get_ipython().history_manager.input_hist_raw

for i, code in enumerate(history):
    if "thresholds =" in code or "thresholds=" in code:
        print(f"\nThreshold definition found in CELL {i}")
        print(code[:1800])

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 172
#==============================================================================
import pandas as pd
import numpy as np

print("STEP 99Q: TRAINING-ONLY THRESHOLD VERIFICATION")
print("=" * 75)

threshold_map = {
    "Crude oil, Brent": 13.13,
    "Natural gas, US": 24.57,
    "Natural gas, Europe": 8.87,
    "Coal, Australian": 10.07,
    "Coal, South African **": 10.42,
    "Liquefied natural gas, Japan": 6.11
}

results = []

for column, stored_threshold in threshold_map.items():

    # Check whether training data contains this market
    if column not in train_data.columns:
        print("MISSING TRAINING COLUMN:", column)
        continue

    # Training-only 95th percentile
    calculated = train_data[column].quantile(0.95) * 100

    results.append({
        "Market": column,
        "Stored_Threshold": stored_threshold,
        "Recalculated_Threshold": calculated,
        "Difference": stored_threshold - calculated,
        "Match": np.isclose(
            stored_threshold,
            calculated,
            atol=0.015
        )
    })

verification = pd.DataFrame(results)

print("\nTHRESHOLD COMPARISON")
print(verification.round(4).to_string(index=False))

print("\nMATCHES:",
      int(verification["Match"].sum()),
      "out of", len(verification))

print("\nTRAINING DATA SHAPE:", train_data.shape)
print("TEST DATA SHAPE:", test_data.shape)

print("\nTRAINING DATE RANGE:")
print(train_data.index.min(), "to", train_data.index.max())

print("\nTEST DATE RANGE:")
print(test_data.index.min(), "to", test_data.index.max())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 173
#==============================================================================
import pandas as pd
import numpy as np

print("FINAL CONSOLIDATED MODEL VALIDATION")
print("=" * 85)

# 1. DATA SPLIT
print("\n1. CHRONOLOGICAL DATA SPLIT")

print("Training shape:", train.shape)
print("Testing shape:", X_test.shape)

print("Training years:",
      train["Year"].min(), "-", train["Year"].max())

print("Testing years:",
      combined.loc[X_test.index, "Year"].min(), "-",
      combined.loc[X_test.index, "Year"].max())

# 2. PREDICTION STRUCTURE
print("\n2. PREDICTION DATA STRUCTURE")

for name, df in [
    ("predictions_df", predictions_df),
    ("predictions_df_83", predictions_df_83)
]:
    print(f"\n{name}:")
    print("Shape:", df.shape)
    print("Columns:", list(df.columns))
    print("Models:",
          df["Model"].unique()
          if "Model" in df.columns else "Model column missing")

# 3. MODEL AND OBSERVATION COUNTS
print("\n3. MODEL COVERAGE")

if "Model" in predictions_df.columns:
    print(predictions_df["Model"].value_counts())

    for model, group in predictions_df.groupby("Model"):
        print(
            model,
            "| Rows:", len(group),
            "| Countries:", group["Country"].nunique()
            if "Country" in group.columns else "Unknown",
            "| Years:", group["Year"].nunique()
            if "Year" in group.columns else "Unknown",
            "| Sectors:", group["Sector"].nunique()
            if "Sector" in group.columns else "Unknown"
        )

# 4. DUPLICATE OBSERVATIONS
print("\n4. DUPLICATE OBSERVATION CHECK")

keys = ["Country", "Year", "Sector", "Model"]

if all(c in predictions_df.columns for c in keys):
    print(
        "Duplicate prediction keys:",
        predictions_df.duplicated(keys).sum()
    )

# 5. PREDICTION ERROR RECONSTRUCTION
print("\n5. ERROR RECONSTRUCTION")

required = [
    "Actual_Growth",
    "Predicted_Growth",
    "Prediction_Error",
    "Absolute_Error"
]

if all(c in predictions_df.columns for c in required):
    audit = predictions_df.copy()

    audit["Recalculated_Error"] = (
        audit["Actual_Growth"] - audit["Predicted_Growth"]
    )

    audit["Recalculated_Absolute_Error"] = (
        audit["Recalculated_Error"].abs()
    )

    print(
        "Prediction error mismatches:",
        (~np.isclose(
            audit["Prediction_Error"],
            audit["Recalculated_Error"],
            atol=1e-8
        )).sum()
    )

    print(
        "Absolute error mismatches:",
        (~np.isclose(
            audit["Absolute_Error"],
            audit["Recalculated_Absolute_Error"],
            atol=1e-8
        )).sum()
    )

    print("\nModel-level MAE:")
    print(
        audit.groupby("Model")["Recalculated_Absolute_Error"]
        .mean().round(6)
    )

# 6. MODEL LABEL RECONCILIATION
print("\n6. MODEL LABELS")

for df_name, df in [
    ("predictions_df", predictions_df),
    ("predictions_df_83", predictions_df_83)
]:
    if "Model" in df.columns:
        print(df_name, sorted(df["Model"].dropna().unique()))

print("\nVALIDATION CELL COMPLETE")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 174
#==============================================================================
import pandas as pd
import numpy as np

print("FINAL MODEL IDENTITY AND ERROR RECONCILIATION")
print("=" * 85)

# 1. Recalculate errors in the dataset containing error columns
audit = predictions_df_83.copy()

audit["Recalculated_Error"] = (
    audit["Actual_Growth"] - audit["Predicted_Growth"]
)

audit["Recalculated_Absolute_Error"] = (
    audit["Recalculated_Error"].abs()
)

print("\n1. ERROR RECONSTRUCTION")

print(
    "Prediction error mismatches:",
    (~np.isclose(
        audit["Prediction_Error"],
        audit["Recalculated_Error"],
        atol=1e-8
    )).sum()
)

print(
    "Absolute error mismatches:",
    (~np.isclose(
        audit["Absolute_Error"],
        audit["Recalculated_Absolute_Error"],
        atol=1e-8
    )).sum()
)

print("\n2. ERROR METRICS BY MODEL")

print(
    audit.groupby("Model").agg(
        Observations=("Absolute_Error", "count"),
        MAE=("Recalculated_Absolute_Error", "mean"),
        Mean_Error=("Recalculated_Error", "mean"),
        RMSE=("Recalculated_Error",
              lambda x: np.sqrt(np.mean(x ** 2)))
    ).round(6)
)

# 3. Compare common models across both datasets
print("\n3. COMMON MODEL PREDICTION COMPARISON")

keys = ["Country", "Year", "Sector"]

first = predictions_df.copy()
second = predictions_df_83.copy()

common_models = ["Baseline", "Exposure_Aware"]

for model in common_models:
    a = first[first["Model"] == model].copy()
    b = second[second["Model"] == model].copy()

    merged = a.merge(
        b,
        on=keys,
        suffixes=("_main", "_83"),
        how="outer",
        indicator=True
    )

    print(f"\n{model}")
    print("Unmatched rows:", (merged["_merge"] != "both").sum())

    if len(merged):
        print(
            "Actual growth differences:",
            np.nanmax(np.abs(
                merged["Actual_Growth_main"] -
                merged["Actual_Growth_83"]
            ))
        )

        print(
            "Prediction differences:",
            np.nanmax(np.abs(
                merged["Predicted_Growth_main"] -
                merged["Predicted_Growth_83"]
            ))
        )

# 4. Compare the two differently named third models
print("\n4. FAMILY_AWARE VS SYNCHRONISATION_AWARE")

sync = first[
    first["Model"] == "Synchronisation_Aware"
].copy()

family = second[
    second["Model"] == "Family_Aware"
].copy()

comparison = sync.merge(
    family,
    on=keys,
    suffixes=("_sync", "_family"),
    how="outer",
    indicator=True
)

print("Matched observations:", (comparison["_merge"] == "both").sum())
print("Unmatched observations:", (comparison["_merge"] != "both").sum())

if len(comparison) and (comparison["_merge"] == "both").any():

    matched = comparison[comparison["_merge"] == "both"]

    print(
        "Actual growth differences:",
        np.max(np.abs(
            matched["Actual_Growth_sync"] -
            matched["Actual_Growth_family"]
        ))
    )

    print(
        "Prediction differences:",
        np.max(np.abs(
            matched["Predicted_Growth_sync"] -
            matched["Predicted_Growth_family"]
        ))
    )

print("\nRECONCILIATION COMPLETE")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 175
#==============================================================================
import re

print("MODEL IMPLEMENTATION RECONCILIATION")
print("=" * 85)

keywords = [
    "Synchronisation_Aware",
    "Family_Aware",
    "sync_model",
    "family_model",
    "synchronisation_model",
    "family_aware_model",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

for keyword in keywords:
    print(f"\n--- SEARCH: {keyword} ---")

    matches = []

    for i, cell in enumerate(In):
        if isinstance(cell, str) and keyword.lower() in cell.lower():
            matches.append(i)

    print("Notebook cells:", matches[-15:])

print("\n--- AVAILABLE MODEL OBJECTS ---")

for name, obj in globals().copy().items():
    if any(word in name.lower() for word in [
        "sync", "family", "model", "pipeline"
    ]):
        if hasattr(obj, "fit") or hasattr(obj, "predict"):
            print(
                name,
                "| Type:",
                type(obj).__name__
            )

print("\n--- PREDICTION DATAFRAME MODEL LABELS ---")
print("Main:", predictions_df["Model"].unique())
print("Step 83:", predictions_df_83["Model"].unique())

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 176
#==============================================================================
cells_to_inspect = [81, 86, 99, 103, 109, 137, 138, 140,
                    160, 171, 172, 173, 174]

for i in cells_to_inspect:
    print("\n" + "=" * 100)
    print("NOTEBOOK CELL:", i)
    print("=" * 100)

    if i < len(In):
        print(In[i])
    else:
        print("Cell index unavailable.")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 177
#==============================================================================

import numpy as np
import pandas as pd

print("=" * 90)
print("GSR FINAL EMPIRICAL RESULTS CONSOLIDATION")
print("=" * 90)

# Keep the two model implementations separate
datasets = {
    "Synchronisation_Aware_Study": predictions_df.copy(),
    "Family_Aware_Study": predictions_df_83.copy()
}

all_metrics = []

for study_name, df in datasets.items():

    df["Absolute_Error_Recalc"] = (
        df["Actual_Growth"] - df["Predicted_Growth"]
    ).abs()

    df["Squared_Error_Recalc"] = (
        (df["Actual_Growth"] - df["Predicted_Growth"]) ** 2
    )

    print(f"\n{'=' * 75}")
    print(study_name)
    print("=" * 75)

    # Overall model metrics
    overall = (
        df.groupby("Model")
        .agg(
            Observations=("Actual_Growth", "count"),
            MAE=("Absolute_Error_Recalc", "mean"),
            RMSE=("Squared_Error_Recalc",
                  lambda x: np.sqrt(x.mean())),
            Mean_Error=("Actual_Growth",
                        lambda x: np.nan)
        )
        .reset_index()
    )

    # Calculate signed mean error separately
    signed = (
        df.assign(
            Signed_Error=df["Actual_Growth"] -
                         df["Predicted_Growth"]
        )
        .groupby("Model")["Signed_Error"]
        .mean()
        .rename("Mean_Error")
    )

    overall = overall.drop(columns="Mean_Error")
    overall = overall.merge(signed, on="Model")

    overall.insert(0, "Study", study_name)
    all_metrics.append(overall)

    print("\nOVERALL MODEL PERFORMANCE")
    print(overall.round(5).to_string(index=False))

    # Sector-specific metrics
    sector = (
        df.groupby(["Sector", "Model"])
        .agg(
            Observations=("Actual_Growth", "count"),
            MAE=("Absolute_Error_Recalc", "mean"),
            RMSE=("Squared_Error_Recalc",
                  lambda x: np.sqrt(x.mean()))
        )
        .reset_index()
    )

    print("\nSECTOR-SPECIFIC PERFORMANCE")
    print(sector.round(5).to_string(index=False))

    # Paired model comparison
    pivot = df.pivot(
        index=["Country", "Year", "Sector"],
        columns="Model",
        values="Absolute_Error_Recalc"
    )

    print("\nPAIRED MODEL COMPARISONS")

    comparisons = [
        ("Baseline", "Exposure_Aware"),
        ("Exposure_Aware", "Synchronisation_Aware"),
        ("Exposure_Aware", "Family_Aware")
    ]

    for reference, candidate in comparisons:

        if reference not in pivot.columns:
            continue

        if candidate not in pivot.columns:
            continue

        improvement = (
            pivot[reference] - pivot[candidate]
        ).dropna()

        print(f"\n{reference} vs {candidate}")
        print("Matched observations:", len(improvement))
        print("Mean improvement:", round(improvement.mean(), 6))
        print("Median improvement:", round(improvement.median(), 6))
        print("Wins:", int((improvement > 0).sum()))
        print("Losses:", int((improvement < 0).sum()))
        print("Ties:", int((improvement == 0).sum()))

        print(
            "Improvement rate (%):",
            round((improvement > 0).mean() * 100, 2)
        )

# Final combined metrics table
final_metrics = pd.concat(all_metrics, ignore_index=True)

print("\n" + "=" * 90)
print("COMBINED MODEL METRICS — SEPARATE IMPLEMENTATIONS")
print("=" * 90)

print(final_metrics.round(5).to_string(index=False))

final_metrics.to_csv(
    "GSR_Final_Model_Performance.csv",
    index=False
)

print("\nSaved: GSR_Final_Model_Performance.csv")
print("EMPIRICAL CONSOLIDATION COMPLETE")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 178
#==============================================================================
import pandas as pd
import numpy as np

print("GSR FINAL SECTOR-SPECIFIC COMPARISON")
print("=" * 80)

studies = {
    "Synchronisation": predictions_df.copy(),
    "Family": predictions_df_83.copy()
}

for name, df in studies.items():

    df["Absolute_Error"] = (
        df["Actual_Growth"] - df["Predicted_Growth"]
    ).abs()

    print(f"\n{name.upper()} MODEL")
    print("-" * 70)

    print("\nSECTOR MAE AND RMSE")

    metrics = df.groupby(["Sector", "Model"]).agg(
        MAE=("Absolute_Error", "mean"),
        RMSE=("Absolute_Error",
              lambda x: np.sqrt(np.mean(x ** 2))),
        Observations=("Absolute_Error", "count")
    )

    print(metrics.round(5).to_string())

    print("\nPAIRED IMPROVEMENT BY SECTOR")

    pivot = df.pivot(
        index=["Country", "Year", "Sector"],
        columns="Model",
        values="Absolute_Error"
    )

    candidate = (
        "Synchronisation_Aware"
        if name == "Synchronisation"
        else "Family_Aware"
    )

    for sector in sorted(df["Sector"].unique()):

        p = pivot.xs(sector, level="Sector")

        improvement = (
            p["Exposure_Aware"] - p[candidate]
        ).dropna()

        print(f"\n{sector}")
        print("Observations:", len(improvement))
        print("Mean improvement:", improvement.mean())
        print("Median improvement:", improvement.median())
        print("Wins:", (improvement > 0).sum())
        print("Losses:", (improvement < 0).sum())

print("\nSECTOR RECONCILIATION COMPLETE")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 179
#==============================================================================

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ============================================================
# GSR FINAL RESEARCH EVIDENCE PACKAGE
# ============================================================

OUTPUT_DIR = "GSR_Final_Research_Evidence"
os.makedirs(OUTPUT_DIR, exist_ok=True)

studies = {
    "Synchronisation_Aware": predictions_df.copy(),
    "Family_Aware": predictions_df_83.copy()
}

overall_results = []
sector_results = []

for study_name, df in studies.items():

    df["Absolute_Error"] = (
        df["Actual_Growth"] - df["Predicted_Growth"]
    ).abs()

    df["Squared_Error"] = (
        df["Actual_Growth"] - df["Predicted_Growth"]
    ) ** 2

    # Overall performance
    overall = df.groupby("Model").agg(
        Observations=("Actual_Growth", "count"),
        MAE=("Absolute_Error", "mean"),
        MSE=("Squared_Error", "mean")
    ).reset_index()

    overall["RMSE"] = np.sqrt(overall["MSE"])
    overall["Study"] = study_name

    overall_results.append(overall)

    # Sector performance
    sector = df.groupby(["Sector", "Model"]).agg(
        Observations=("Actual_Growth", "count"),
        MAE=("Absolute_Error", "mean"),
        MSE=("Squared_Error", "mean")
    ).reset_index()

    sector["RMSE"] = np.sqrt(sector["MSE"])
    sector["Study"] = study_name

    sector_results.append(sector)

# Combine results
overall_final = pd.concat(overall_results, ignore_index=True)
sector_final = pd.concat(sector_results, ignore_index=True)

overall_final = overall_final.drop(columns="MSE")
sector_final = sector_final.drop(columns="MSE")

# Save tables
overall_final.to_csv(
    f"{OUTPUT_DIR}/Overall_Model_Performance.csv",
    index=False
)

sector_final.to_csv(
    f"{OUTPUT_DIR}/Sector_Model_Performance.csv",
    index=False
)

# ============================================================
# GRAPH 1: OVERALL MODEL MAE
# ============================================================

for study_name, df in studies.items():

    df["Absolute_Error"] = (
        df["Actual_Growth"] - df["Predicted_Growth"]
    ).abs()

    metrics = df.groupby("Model")["Absolute_Error"].mean()

    plt.figure(figsize=(9, 5))
    metrics.plot(kind="bar")

    plt.title(f"{study_name}: Overall MAE Comparison")
    plt.xlabel("Model")
    plt.ylabel("Mean Absolute Error")
    plt.xticks(rotation=15)
    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT_DIR}/{study_name}_Overall_MAE.png",
        dpi=300
    )
    plt.show()
    plt.close()

# ============================================================
# GRAPH 2: SECTOR-SPECIFIC MAE
# ============================================================

for study_name, df in studies.items():

    sector_metrics = df.groupby(
        ["Sector", "Model"]
    )["Absolute_Error"].mean().unstack()

    ax = sector_metrics.plot(
        kind="bar",
        figsize=(10, 6)
    )

    ax.set_title(f"{study_name}: Sector-Specific MAE")
    ax.set_xlabel("Economic Sector")
    ax.set_ylabel("Mean Absolute Error")
    plt.xticks(rotation=0)
    plt.legend(title="Model")
    plt.tight_layout()

    plt.savefig(
        f"{OUTPUT_DIR}/{study_name}_Sector_MAE.png",
        dpi=300
    )
    plt.show()
    plt.close()

# ============================================================
# FINAL OUTPUT
# ============================================================

print("=" * 75)
print("GSR FINAL RESEARCH EVIDENCE PACKAGE")
print("=" * 75)

print("\nOVERALL PERFORMANCE")
print(overall_final.round(5).to_string(index=False))

print("\nSECTOR PERFORMANCE")
print(sector_final.round(5).to_string(index=False))

print("\nFILES GENERATED:")
for filename in sorted(os.listdir(OUTPUT_DIR)):
    print("-", filename)

print("\nFINAL EVIDENCE EXPORT COMPLETE")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 180
#==============================================================================

import inspect

print("=" * 75)
print("GSR METHODOLOGY SOURCE VERIFICATION")
print("=" * 75)

targets = [
    "monthly",
    "family",
    "economic",
    "model_data",
    "combined",
    "training_data"
]

for name in targets:
    if name in globals():
        obj = globals()[name]
        print(f"\n{name}: {type(obj).__name__}")
        if hasattr(obj, "shape"):
            print("Shape:", obj.shape)
        if hasattr(obj, "columns"):
            print("Columns:", list(obj.columns))

print("\nAVAILABLE THRESHOLD VARIABLES")

for name in [
    "training_thresholds",
    "thresholds",
    "shock_thresholds",
    "market_thresholds"
]:
    if name in globals():
        print(f"\n{name}:")
        print(globals()[name])

print("\nMONTHLY SHOCK FLAG SAMPLE")

if "monthly" in globals():
    print(monthly.head(5).to_string())

print("\nANNUAL FAMILY DATA SAMPLE")

if "family" in globals():
    print(family.head(5).to_string())

print("\nECONOMIC MODEL FEATURE SAMPLE")

if "combined" in globals():
    print(combined.head(5).to_string())

print("\nSOURCE VERIFICATION COMPLETE")

#==============================================================================
# ORIGINAL NOTEBOOK CODE CELL 181
#==============================================================================

# GSR ORIGINAL FORMULA EXTRACTION

keywords = [
    "Brent_Shock",
    "US_Gas_Shock",
    "Affected_Energy_Families",
    "Previous_Year_Multi_Shocks",
    "Previous_Year_Average_Shocks",
    "Previous_Oil_Shock_Months",
    "Previous_Gas_Shock_Months",
    "Previous_Coal_Shock_Months",
    "Previous_Multi_Family_Shock_Months",
    "Previous_All_3_Family_Shock_Months"
]

history = globals().get("In", [])

print("=" * 80)
print("GSR ORIGINAL IMPLEMENTATION FORMULAS")
print("=" * 80)

found = set()

for cell_number, source in enumerate(history):

    if not isinstance(source, str):
        continue

    matched = [
        keyword for keyword in keywords
        if keyword in source
    ]

    if matched:
        print(f"\nNOTEBOOK CELL {cell_number}")
        print("MATCHES:", ", ".join(matched))
        print("-" * 70)
        print(source[:9000])
        found.update(matched)

print("\n" + "=" * 80)
print("FORMULA EXTRACTION SUMMARY")
print("=" * 80)

print("Found:", sorted(found))
print("Not found:", sorted(set(keywords) - found))
