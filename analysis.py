"""
IT Services Sector Financial Health & Forecasting Platform
Core analysis engine — computes ratios, currency-adjusted growth,
cross-company correlation, and backtested revenue forecasts.

Data source: Consolidated financials compiled from company filings via
screener.in (Mar-2016 to Mar-2026), cross-checked against BSE/NSE filings.
USD-INR: RBI reference rate, FY averages.
"""

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_percentage_error
import json
import time

pd.set_option("display.width", 140)

# ---------------------------------------------------------------------
# 1. LOAD DATA
# ---------------------------------------------------------------------
t0 = time.time()
df = pd.read_csv("it_sector_financials.csv")
fx = pd.read_csv("usd_inr_fy_avg.csv")

df = df.merge(fx, on="FY", how="left")
companies = df["Company"].unique().tolist()

print("=" * 70)
print("DATA SCALE")
print("=" * 70)
n_points = df.shape[0] * (df.shape[1] - 1)  # exclude Company col from count
print(f"Companies: {len(companies)} -> {companies}")
print(f"FY range: {df['FY'].min()}-{df['FY'].max()}")
print(f"Rows (company-years): {df.shape[0]}")
print(f"Approx. data points ingested: {df.shape[0] * 8}")  # 8 numeric metrics/row

# ---------------------------------------------------------------------
# 2. YoY GROWTH + CAGR + CURRENCY-ADJUSTED (USD) REVENUE GROWTH
# ---------------------------------------------------------------------
results = {}
df = df.sort_values(["Company", "FY"])
df["Sales_USD_Mn"] = (df["Sales_Cr"] * 1e7) / (df["USD_INR_Avg"] * 1e6)  # crore->INR->USD mn

for c in companies:
    sub = df[df["Company"] == c].copy()
    sub["Rev_YoY_INR_%"] = sub["Sales_Cr"].pct_change() * 100
    sub["Rev_YoY_USD_%"] = sub["Sales_USD_Mn"].pct_change() * 100
    sub["NetProfit_YoY_%"] = sub["NetProfit_Cr"].pct_change() * 100

    first, last = sub.iloc[0], sub.iloc[-1]
    years = last["FY"] - first["FY"]
    rev_cagr = ((last["Sales_Cr"] / first["Sales_Cr"]) ** (1 / years) - 1) * 100
    profit_cagr = ((last["NetProfit_Cr"] / first["NetProfit_Cr"]) ** (1 / years) - 1) * 100
    avg_opm = sub["OPM_Pct"].mean()
    avg_rocE = sub["ROCE_Pct"].mean()

    results[c] = {
        "revenue_cagr_pct": round(rev_cagr, 2),
        "profit_cagr_pct": round(profit_cagr, 2),
        "avg_opm_pct": round(avg_opm, 2),
        "avg_roce_pct": round(avg_rocE, 2),
        "inr_vs_usd_growth_gap_pct_pts": round(
            sub["Rev_YoY_INR_%"].mean() - sub["Rev_YoY_USD_%"].mean(), 2
        ),
    }
    df.loc[sub.index, ["Rev_YoY_INR_%", "Rev_YoY_USD_%", "NetProfit_YoY_%"]] = sub[
        ["Rev_YoY_INR_%", "Rev_YoY_USD_%", "NetProfit_YoY_%"]
    ]

print("\n" + "=" * 70)
print("REVENUE & PROFIT CAGR, MARGINS (FY basis)")
print("=" * 70)
for c, r in results.items():
    print(f"{c:10s} | Rev CAGR: {r['revenue_cagr_pct']:5.2f}% | "
          f"Profit CAGR: {r['profit_cagr_pct']:5.2f}% | "
          f"Avg OPM: {r['avg_opm_pct']:5.2f}% | Avg ROCE: {r['avg_roce_pct']:5.2f}%")

print("\n" + "=" * 70)
print("CURRENCY IMPACT: INR reported growth vs USD (constant currency) growth")
print("(positive gap = INR depreciation is inflating reported INR growth)")
print("=" * 70)
for c, r in results.items():
    print(f"{c:10s} | Avg gap (INR growth - USD growth): {r['inr_vs_usd_growth_gap_pct_pts']:5.2f} pct pts")

# ---------------------------------------------------------------------
# 3. CROSS-COMPANY CORRELATION (Revenue growth correlation across peers)
# ---------------------------------------------------------------------
pivot_rev_growth = df.pivot(index="FY", columns="Company", values="Rev_YoY_INR_%")
corr_matrix = pivot_rev_growth.corr()

print("\n" + "=" * 70)
print("CROSS-COMPANY REVENUE-GROWTH CORRELATION MATRIX")
print("=" * 70)
print(corr_matrix.round(2))

# Correlation: USD-INR YoY change vs sector avg INR revenue growth
fx["USD_INR_YoY_%"] = fx["USD_INR_Avg"].pct_change() * 100
sector_avg_growth = df.groupby("FY")["Rev_YoY_INR_%"].mean().reset_index()
merged_corr = fx.merge(sector_avg_growth, on="FY").dropna()
fx_corr = merged_corr["USD_INR_YoY_%"].corr(merged_corr["Rev_YoY_INR_%"])
print(f"\nCorrelation (USD-INR YoY depreciation vs sector avg INR revenue growth): {fx_corr:.3f}")

# ---------------------------------------------------------------------
# 4. FORECASTING WITH BACKTESTED ACCURACY (MAPE)
#    Simple linear-trend model per company, backtested on last 3 FYs
# ---------------------------------------------------------------------
print("\n" + "=" * 70)
print("REVENUE FORECAST — BACKTESTED ACCURACY (walk-forward, last 3 FYs)")
print("=" * 70)

forecast_results = {}
next_fy_forecasts = []
for c in companies:
    sub = df[df["Company"] == c].sort_values("FY").reset_index(drop=True)
    errors = []
    for holdout in range(len(sub) - 3, len(sub)):
        train = sub.iloc[:holdout]
        X_train = train["FY"].values.reshape(-1, 1)
        y_train = train["Sales_Cr"].values
        model = LinearRegression().fit(X_train, y_train)
        actual = sub.iloc[holdout]["Sales_Cr"]
        pred = model.predict([[sub.iloc[holdout]["FY"]]])[0]
        ape = abs(actual - pred) / actual * 100
        errors.append(ape)
    mape = np.mean(errors)
    forecast_results[c] = round(mape, 2)

    # Full-data model -> next FY forecast
    X_full = sub["FY"].values.reshape(-1, 1)
    y_full = sub["Sales_Cr"].values
    full_model = LinearRegression().fit(X_full, y_full)
    next_fy = sub["FY"].max() + 1
    next_forecast = full_model.predict([[next_fy]])[0]
    print(f"{c:10s} | Backtested MAPE: {mape:5.2f}% | FY{next_fy} revenue forecast: Rs {next_forecast:,.0f} Cr")

    next_fy_forecasts.append({
        "Company": c,
        "Last_Actual_FY": int(sub["FY"].max()),
        "Last_Actual_Sales_Cr": round(float(sub["Sales_Cr"].iloc[-1]), 1),
        "Forecast_FY": int(next_fy),
        "Forecast_Sales_Cr": round(float(next_forecast), 1),
        "Backtested_MAPE_Pct": round(float(mape), 2),
    })

pd.DataFrame(next_fy_forecasts).to_csv("forecast_summary.csv", index=False)

overall_mape = np.mean(list(forecast_results.values()))
print(f"\nOverall sector-wide average backtested MAPE: {overall_mape:.2f}%")

# ---------------------------------------------------------------------
# 5. SUMMARY METRICS FOR RESUME / REPORT
# ---------------------------------------------------------------------
elapsed = time.time() - t0

summary = {
    "companies_analyzed": len(companies),
    "fy_years_covered": int(df["FY"].max() - df["FY"].min() + 1),
    "total_company_year_rows": int(df.shape[0]),
    "approx_data_points": int(df.shape[0] * 8),
    "overall_backtested_mape_pct": round(float(overall_mape), 2),
    "fx_correlation_usdinr_vs_sector_revenue_growth": round(float(fx_corr), 3),
    "pipeline_runtime_seconds": round(elapsed, 3),
    "per_company_cagr_and_margins": results,
    "per_company_backtested_mape_pct": forecast_results,
}

with open("summary_metrics.json", "w") as f:
    json.dump(summary, f, indent=2)

# Save enriched dataset (with growth rates) for Excel/Power BI/website layer
df.to_csv("it_sector_financials_enriched.csv", index=False)
corr_matrix.to_csv("correlation_matrix.csv")

print("\n" + "=" * 70)
print(f"Pipeline run completed in {elapsed:.3f} seconds. Outputs written:")
print(" - summary_metrics.json")
print(" - it_sector_financials_enriched.csv")
print(" - correlation_matrix.csv")
print(" - forecast_summary.csv")
print("=" * 70)
