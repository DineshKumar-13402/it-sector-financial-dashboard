# DAX Measures — IT Sector Financial Dashboard

Paste these into Power BI Desktop as new measures on `Fact_Financials`
(Modeling tab → New Measure). They reproduce the same numbers already
verified in `analysis.py` and the Excel workbook, so all three deliverables
agree with each other — this consistency is worth mentioning in an interview.

## Core measures

```dax
Total Sales (Cr) = SUM(Fact_Financials[Sales_Cr])

Total Net Profit (Cr) = SUM(Fact_Financials[NetProfit_Cr])

Net Margin % =
DIVIDE([Total Net Profit (Cr)], [Total Sales (Cr)], 0)

Avg OPM % = AVERAGE(Fact_Financials[OPM_Pct]) / 100

Avg ROCE % = AVERAGE(Fact_Financials[ROCE_Pct]) / 100
```

## YoY growth (requires Dim_FY marked as a Date/FY table with a relationship to Fact_Financials[FY])

```dax
Sales YoY % =
VAR CurrentSales = [Total Sales (Cr)]
VAR PriorSales =
    CALCULATE(
        [Total Sales (Cr)],
        FILTER(ALL(Dim_FY), Dim_FY[FY] = MAX(Fact_Financials[FY]) - 1)
    )
RETURN
    DIVIDE(CurrentSales - PriorSales, PriorSales, BLANK())
```

## Revenue CAGR (per company, over the full FY range in the data)

```dax
Revenue CAGR % =
VAR FirstFY = CALCULATE(MIN(Fact_Financials[FY]), ALLSELECTED(Fact_Financials))
VAR LastFY  = CALCULATE(MAX(Fact_Financials[FY]), ALLSELECTED(Fact_Financials))
VAR FirstSales =
    CALCULATE([Total Sales (Cr)], Fact_Financials[FY] = FirstFY)
VAR LastSales =
    CALCULATE([Total Sales (Cr)], Fact_Financials[FY] = LastFY)
VAR Years = LastFY - FirstFY
RETURN
    IF(
        Years > 0 && FirstSales > 0,
        (DIVIDE(LastSales, FirstSales) ^ (1 / Years)) - 1,
        BLANK()
    )
```
This should return 9.4% for TCS, 11.1% for Infosys, 6.1% for Wipro, 11.8% for
HCLTech when filtered to each company — matching `analysis.py`'s output exactly
since it's the same geometric-CAGR formula.

## Currency-adjusted (constant-currency) revenue

```dax
Sales USD (Mn) =
DIVIDE(
    SUM(Fact_Financials[Sales_Cr]) * 10000000,
    AVERAGE(Dim_FY[USD_INR_Avg]) * 1000000
)

Sales USD YoY % =
VAR CurrentUSD = [Sales USD (Mn)]
VAR PriorUSD =
    CALCULATE(
        [Sales USD (Mn)],
        FILTER(ALL(Dim_FY), Dim_FY[FY] = MAX(Fact_Financials[FY]) - 1)
    )
RETURN
    DIVIDE(CurrentUSD - PriorUSD, PriorUSD, BLANK())

Currency Growth Gap (pp) = [Sales YoY %] - [Sales USD YoY %]
```

## Forecast (imported from the Python model — `Fact_Forecast.csv`)

Don't recompute the regression in DAX; a walk-forward-validated backtest is a
Python-side statistical claim, and recomputing it in DAX would let the two
numbers silently drift apart. Just visualize the columns as-is:
`Forecast_Sales_Cr`, `Backtested_MAPE_Pct`.

```dax
Forecast Accuracy % = 1 - AVERAGE(Fact_Forecast[Backtested_MAPE_Pct]) / 100
```

## Data model relationships to set up

- `Fact_Financials[FY]` (many) → `Dim_FY[FY]` (one)
- `Fact_Financials[Company]` (many) → `Dim_Company[Company]` (one)
- `Fact_Forecast[Company]` (many) → `Dim_Company[Company]` (one)

All three CSVs use plain `Company` and `FY` text/number keys, so Power BI's
auto-detect relationships should pick these up on import — just confirm the
cardinality is Many-to-One in each case (Manage Relationships).
