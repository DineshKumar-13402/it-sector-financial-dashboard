# Building the Power BI Report

**Important, upfront:** Power BI Desktop is a Windows-only application and
isn't installed in this sandbox, so I couldn't generate a `.pbix` file
directly. What I built instead is the complete, verified data model (star
schema + DAX measures) so the actual Power BI build in your Desktop app is
~20 minutes of following steps below, not modeling from scratch.

## 1. Import the data

Open Power BI Desktop → **Get Data → Text/CSV** → import all four files:
- `Fact_Financials.csv`
- `Dim_Company.csv`
- `Dim_FY.csv`
- `Fact_Forecast.csv`

## 2. Set data types

In Power Query Editor, confirm:
- `FY` → Whole Number (in all three FY-containing tables)
- `*_Pct` columns → Decimal Number
- `Company` → Text

## 3. Build relationships

Go to **Model view** and confirm/create:
- `Fact_Financials[FY]` → `Dim_FY[FY]` (Many-to-One)
- `Fact_Financials[Company]` → `Dim_Company[Company]` (Many-to-One)
- `Fact_Forecast[Company]` → `Dim_Company[Company]` (Many-to-One)

## 4. Add the DAX measures

Copy each measure from `DAX_Measures.md` into **New Measure** on
`Fact_Financials` (or `Fact_Forecast` for the accuracy measure).

## 5. Build the report page — recommended layout

| Visual | Fields |
|---|---|
| KPI cards (top row) | `Total Sales (Cr)`, `Avg ROCE %`, `Revenue CAGR %`, `Forecast Accuracy %` |
| Line chart | X: `Dim_FY[FY]`, Y: `Total Sales (Cr)`, Legend: `Company` |
| Clustered bar | X: `Company`, Y: `Avg OPM %` and `Avg ROCE %` (two measures) |
| Bar chart | X: `Company`, Y: `Currency Growth Gap (pp)` |
| Matrix table | Rows: `Company`, Columns: `Dim_FY[FY]`, Values: `Sales YoY %` |
| Slicer | `Dim_Company[Company]` and `Dim_FY[FY]` (range slider) |

## 6. Match it to the web dashboard's numbers

Once built, sanity-check these against `analysis.py`'s printed output and
`summary_metrics.json` — they should match exactly since both use the same
underlying formula:
- TCS Revenue CAGR ≈ 9.41%
- Infosys Revenue CAGR ≈ 11.08%
- Overall backtested MAPE ≈ 3.42%

If a number doesn't match, it's almost always a filter context issue in the
DAX (e.g. `ALLSELECTED` vs `ALL`) — check that first before assuming the data
is wrong; this is a very common, very explainable Power BI debugging story
for an interview.

## 7. Publish (optional)

**Publish → Power BI Service** (needs a free Power BI account) gives you a
shareable report link, or **File → Export → PDF** for a static version to
attach alongside your resume.
