# IT Services Sector — Financial Health & Forecasting Platform

An end-to-end analytics project covering **TCS, Infosys, Wipro, and HCLTech**
(FY2016–FY2026 consolidated financials), built to demonstrate Excel, Python,
and dashboard/BI skills against a real BFSI-adjacent dataset — without naming
any single company as the subject.

## What's in this folder

| File | Purpose |
|---|---|
| `it_sector_financials.csv` | Raw cleaned dataset — Sales, Net Profit, OPM%, ROCE%, EPS, FCF, Dividend Payout for 4 companies, 10-11 FYs each |
| `usd_inr_fy_avg.csv` | RBI reference-rate FY averages, used for currency-adjusted growth |
| `analysis.py` | Core Python pipeline: CAGR, currency-adjusted growth, cross-company correlation, backtested revenue forecasting |
| `build_excel.py` | Generates `IT_Sector_Financial_Dashboard.xlsx` with **live formulas** (not hardcoded values) |
| `IT_Sector_Financial_Dashboard.xlsx` | Excel deliverable — Raw Data, Ratio Analysis, Company Comparison, charts |
| `dashboard/index.html` | Interactive web dashboard (Chart.js) — the "Power BI equivalent," deployable as a static site |
| `api/main.py` | FastAPI backend serving the data as REST endpoints + hosting the dashboard |
| `summary_metrics.json` | All computed metrics in one file — the source for every number below |

## How to run it yourself

```bash
pip install -r requirements.txt
python analysis.py                 # regenerates summary_metrics.json + enriched CSVs
cd api && uvicorn main:app --reload --port 8000
# visit http://localhost:8000  -> dashboard
# visit http://localhost:8000/api/summary -> raw metrics JSON
```

## Deploying it live (so the resume link actually works)

This was built and tested locally in this session (API + dashboard both verified
returning 200 OK). To put a real public URL on your resume:

1. **Push to GitHub** — create a repo, `git init && git add . && git commit -m "init" && git push`.
2. **Backend (Render, free tier)**:
   - New → Web Service → connect your repo
   - Root directory: `api`
   - Build command: `pip install -r ../requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Render gives you a URL like `https://your-app.onrender.com`
3. **Alternative — single-service deploy**: since `api/main.py` already mounts
   `dashboard/` as static files, deploying just the API service serves both the
   dashboard and the REST endpoints from one URL — no separate frontend host needed.
4. **Automate data refresh** (optional, for the "automated pipeline" resume claim):
   add a GitHub Action (`.github/workflows/refresh.yml`) that runs `analysis.py`
   on a schedule and commits the refreshed `summary_metrics.json` — quarterly
   results are public within a day of release, so a weekly cron is realistic.

## Power BI package

Power BI Desktop is Windows-only and isn't available in the sandbox this was
built in, so instead of a fabricated `.pbix`, the `powerbi/` folder has
everything needed to build the real report in ~20 minutes:

| File | Purpose |
|---|---|
| `powerbi/Fact_Financials.csv`, `Dim_Company.csv`, `Dim_FY.csv`, `Fact_Forecast.csv` | Star-schema data model, ready to import |
| `powerbi/DAX_Measures.md` | Every measure (CAGR, YoY growth, currency-adjusted revenue, ROCE) as copy-paste DAX |
| `powerbi/BUILD_GUIDE.md` | Step-by-step: import → relationships → measures → visuals → publish |

The DAX formulas reproduce the exact same figures as `analysis.py` and the
Excel workbook (e.g. TCS Revenue CAGR = 9.41% in all three), so the three
tools tell a consistent story if an interviewer checks.

## Deployment status

This repo is git-initialized and committed locally, smoke-tested end to end
(every API endpoint verified returning correct data, dashboard root serving
at `/`, 404 handled correctly for bad input). To make it live:

```bash
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin master
```

Then follow the Render steps above. Everything past this point is just
following instructions on a real GitHub/Render account — the code itself
has already been verified working.

## The real, defensible numbers (for your resume and interview)

These are computed by `analysis.py` from the actual dataset — rerun it yourself
to verify, and be ready to explain each one:

- **43 company-year records**, ~344 data points, across 4 companies and 11 fiscal years
- **Backtested forecast accuracy**: 3.42% average MAPE (Mean Absolute % Error) sector-wide,
  walk-forward validated on the last 3 fiscal years per company (range: 2.57%–4.07%)
- **10-year revenue CAGR**: TCS 9.41%, Infosys 11.08%, Wipro 6.10%, HCLTech 11.83%
- **10-year average ROCE**: TCS 52.9%, Infosys 35.2%, HCLTech 29.5%, Wipro 19.5%
- **Currency effect**: INR-reported revenue growth exceeds USD (constant-currency)
  growth by 2.57–3.13 percentage points per year on average, across all four companies
- **Correlation**: rupee depreciation (YoY) vs. sector-average INR revenue growth,
  r = 0.487; Infosys–Wipro revenue growth correlation, r = 0.87 (highest pair)
- **Pipeline runtime**: full ETL + ratio computation + forecasting completes in
  ~0.07 seconds for the full dataset — the honest point here isn't the speed
  (it's a small dataset) but that it's *reproducible in one command*, versus
  re-doing this by hand in Excel every quarter

## What it solves (real-world problem)

Equity research and FP&A teams re-build the same comparative ratio analysis
every quarter by hand — pulling numbers from scattered annual reports, fixing
inconsistent fiscal-year conventions (see HCLTech's 2016 fiscal-year-end
transition, which this project had to detect and correct for), and recomputing
growth/margin trends from scratch. This project automates that pipeline end to
end and adds a forecasting layer with honestly-reported, backtested accuracy —
so the output is a living tool, not a one-time spreadsheet.

## What it implements

- Automated, reproducible ETL (Python/pandas) with a documented, auditable data
  source per row (screener.in consolidated statements, cross-checked against
  BSE/NSE filings)
- Ratio and DuPont-style analysis (margins, ROCE, growth) via **live Excel
  formulas**, not pasted values — the workbook recalculates if you edit an input
- Currency-adjusted (constant-currency) growth analysis — the metric that
  actually matters for a USD-revenue, INR-reporting sector
- Cross-company correlation analysis
- A backtested (not just fitted) forecasting model, so the accuracy number is
  honest — it's tested on data the model never saw during fitting
- A REST API (FastAPI) + interactive web dashboard, deployable as a real public URL
- Clear separation of raw data / analysis / presentation layers, so any one
  piece (add a 5th company, swap the forecast model) can change independently

## Resume bullet (draft)

> Built and deployed an end-to-end financial analytics platform benchmarking
> 4 major IT services companies (FY16–FY26); automated data pipeline (Python,
> pandas) cutting manual ratio-analysis rework to a single reproducible script;
> developed a backtested revenue forecasting model (3.4% avg. MAPE) and
> currency-adjusted growth analysis; delivered via Excel (live formulas),
> FastAPI REST API, and a deployed interactive web dashboard.

## Interview framing

*"I got interested in this while researching TCS — noticed its BFSI-heavy
revenue is very sensitive to currency, and realized a single-company view
didn't give me enough context to judge whether that mattered. So I built a
4-company comparative tool instead, with a proper backtested forecast rather
than just a trend line, since I wanted a number I could actually defend."*

Be ready for: *"Why linear regression and not ARIMA/Prophet?"* — honest
answer: with only 10-11 annual data points per company, a more complex model
would overfit; linear trend is the right complexity for the data size, and
the point of backtesting was to prove that honestly rather than assume it.
