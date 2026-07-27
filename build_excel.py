"""
Builds IT_Sector_Financial_Dashboard.xlsx
Sheets: Raw Data | Ratio Analysis | Company Comparison | Forecast Summary
All ratios/growth figures are LIVE FORMULAS referencing Raw Data, per xlsx skill.
"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.utils import get_column_letter

FONT = "Arial"
HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(name=FONT, bold=True, color="FFFFFF", size=11)
TITLE_FONT = Font(name=FONT, bold=True, size=14, color="1F4E78")
LABEL_FONT = Font(name=FONT, bold=True, size=11)
NORMAL_FONT = Font(name=FONT, size=10)
BLUE_INPUT = Font(name=FONT, size=10, color="0000FF")
THIN = Side(style="thin", color="B7B7B7")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

df = pd.read_csv("it_sector_financials.csv")
companies = ["TCS", "Infosys", "Wipro", "HCLTech"]

wb = Workbook()

# =========================================================
# SHEET 1: RAW DATA
# =========================================================
ws = wb.active
ws.title = "Raw Data"
ws["A1"] = "IT Services Sector — Consolidated Financials (FY2016–FY2026)"
ws["A1"].font = TITLE_FONT
ws["A2"] = "Source: Company filings, compiled via screener.in consolidated financial statements. Figures in Rs. Crores unless noted."
ws["A2"].font = Font(name=FONT, size=9, italic=True, color="666666")

headers = list(df.columns)
start_row = 4
for j, h in enumerate(headers, start=1):
    c = ws.cell(row=start_row, column=j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
    c.border = BORDER
    c.alignment = Alignment(horizontal="center")

for i, row in df.iterrows():
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=start_row + 1 + i, column=j, value=row[h])
        c.font = NORMAL_FONT
        c.border = BORDER
        if h in ("OPM_Pct", "ROCE_Pct", "DividendPayout_Pct"):
            c.number_format = "0.0"

for j, h in enumerate(headers, start=1):
    ws.column_dimensions[get_column_letter(j)].width = max(14, len(h) + 2)

last_row = start_row + len(df)
RAW_LAST_ROW = last_row

# =========================================================
# SHEET 2: RATIO ANALYSIS (per company, per FY) — live formulas
# =========================================================
ws2 = wb.create_sheet("Ratio Analysis")
ws2["A1"] = "Ratio & Growth Analysis (formulas reference 'Raw Data')"
ws2["A1"].font = TITLE_FONT
ws2["A2"] = "Net Margin = Net Profit / Sales.  YoY Growth compares to prior FY row for same company."
ws2["A2"].font = Font(name=FONT, size=9, italic=True, color="666666")

r2_headers = ["Company", "FY", "Sales_Cr", "NetProfit_Cr", "Net_Margin_Pct",
              "Revenue_YoY_Pct", "NetProfit_YoY_Pct", "OPM_Pct", "ROCE_Pct"]
r2_start = 4
for j, h in enumerate(r2_headers, start=1):
    c = ws2.cell(row=r2_start, column=j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
    c.border = BORDER
    c.alignment = Alignment(horizontal="center")

# Build row index map for "previous FY same company" lookups using INDEX/MATCH
for i, row in df.reset_index(drop=True).iterrows():
    r = r2_start + 1 + i
    raw_r = start_row + 1 + i  # corresponding row in Raw Data
    ws2.cell(row=r, column=1, value=f"='Raw Data'!A{raw_r}")
    ws2.cell(row=r, column=2, value=f"='Raw Data'!B{raw_r}")
    ws2.cell(row=r, column=3, value=f"='Raw Data'!C{raw_r}")
    ws2.cell(row=r, column=4, value=f"='Raw Data'!F{raw_r}")
    # Net margin = NetProfit / Sales
    ws2.cell(row=r, column=5, value=f"=D{r}/C{r}").number_format = "0.0%"
    # YoY: find prior FY for same company via INDEX/MATCH on a helper key
    ws2.cell(row=r, column=6, value=(
        f'=IFERROR(C{r}/INDEX($C${r2_start+1}:$C${r2_start+len(df)},'
        f'MATCH(A{r}&"-"&(B{r}-1),$J${r2_start+1}:$J${r2_start+len(df)},0))-1,"")'
    )).number_format = "0.0%"
    ws2.cell(row=r, column=7, value=(
        f'=IFERROR(D{r}/INDEX($D${r2_start+1}:$D${r2_start+len(df)},'
        f'MATCH(A{r}&"-"&(B{r}-1),$J${r2_start+1}:$J${r2_start+len(df)},0))-1,"")'
    )).number_format = "0.0%"
    ws2.cell(row=r, column=8, value=f"='Raw Data'!E{raw_r}/100").number_format = "0.0%"
    ws2.cell(row=r, column=9, value=f"='Raw Data'!H{raw_r}/100").number_format = "0.0%"
    # Hidden helper key column J = Company-FY for MATCH lookups
    ws2.cell(row=r, column=10, value=f"=A{r}&\"-\"&B{r}")
    for col in range(1, 10):
        ws2.cell(row=r, column=col).font = NORMAL_FONT
        ws2.cell(row=r, column=col).border = BORDER

ws2.column_dimensions["J"].hidden = True
for j, h in enumerate(r2_headers, start=1):
    ws2.column_dimensions[get_column_letter(j)].width = max(15, len(h) + 2)

r2_last_row = r2_start + len(df)

# =========================================================
# SHEET 3: COMPANY COMPARISON (summary, latest FY + CAGR)
# =========================================================
ws3 = wb.create_sheet("Company Comparison")
ws3["A1"] = "Company Comparison — Latest FY Snapshot & 10-Year CAGR"
ws3["A1"].font = TITLE_FONT

comp_headers = ["Company", "Latest FY Sales (Cr)", "Latest FY Net Profit (Cr)",
                "Latest Net Margin %", "Avg OPM % (10yr)", "Avg ROCE % (10yr)",
                "Avg YoY Revenue Growth % (10yr)", "Avg YoY Profit Growth % (10yr)"]
c_start = 3
for j, h in enumerate(comp_headers, start=1):
    c = ws3.cell(row=c_start, column=j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
    c.border = BORDER
    c.alignment = Alignment(horizontal="center", wrap_text=True)

for i, comp in enumerate(companies):
    r = c_start + 1 + i
    ws3.cell(row=r, column=1, value=comp).font = NORMAL_FONT
    # Latest FY sales/profit: MAXIFS-style via SUMPRODUCT since MAXIFS needs _xlfn prefix; use safe approach
    ws3.cell(row=r, column=2, value=(
        f"=INDEX('Ratio Analysis'!$C$5:$C${r2_last_row},"
        f"MATCH(1,('Ratio Analysis'!$A$5:$A${r2_last_row}=A{r})*"
        f"('Ratio Analysis'!$B$5:$B${r2_last_row}=MAX(IF('Ratio Analysis'!$A$5:$A${r2_last_row}=A{r},"
        f"'Ratio Analysis'!$B$5:$B${r2_last_row}))),0))"
    ))
    ws3.cell(row=r, column=2).number_format = "#,##0"
    ws3.cell(row=r, column=3, value=(
        f"=INDEX('Ratio Analysis'!$D$5:$D${r2_last_row},"
        f"MATCH(1,('Ratio Analysis'!$A$5:$A${r2_last_row}=A{r})*"
        f"('Ratio Analysis'!$B$5:$B${r2_last_row}=MAX(IF('Ratio Analysis'!$A$5:$A${r2_last_row}=A{r},"
        f"'Ratio Analysis'!$B$5:$B${r2_last_row}))),0))"
    ))
    ws3.cell(row=r, column=3).number_format = "#,##0"
    ws3.cell(row=r, column=4, value=f"=C{r}/B{r}").number_format = "0.0%"
    ws3.cell(row=r, column=5, value=(
        f"=AVERAGEIF('Ratio Analysis'!$A$5:$A${r2_last_row},A{r},"
        f"'Ratio Analysis'!$H$5:$H${r2_last_row})"
    )).number_format = "0.0%"
    ws3.cell(row=r, column=6, value=(
        f"=AVERAGEIF('Ratio Analysis'!$A$5:$A${r2_last_row},A{r},"
        f"'Ratio Analysis'!$I$5:$I${r2_last_row})"
    )).number_format = "0.0%"
    ws3.cell(row=r, column=7, value=(
        f"=AVERAGEIF('Ratio Analysis'!$A$5:$A${r2_last_row},A{r},"
        f"'Ratio Analysis'!$F$5:$F${r2_last_row})"
    )).number_format = "0.0%"
    ws3.cell(row=r, column=8, value=(
        f"=AVERAGEIF('Ratio Analysis'!$A$5:$A${r2_last_row},A{r},"
        f"'Ratio Analysis'!$G$5:$G${r2_last_row})"
    )).number_format = "0.0%"
    for col in range(1, 9):
        ws3.cell(row=r, column=col).border = BORDER
        if col > 1:
            ws3.cell(row=r, column=col).font = NORMAL_FONT

for j, h in enumerate(comp_headers, start=1):
    ws3.column_dimensions[get_column_letter(j)].width = 18

# --- Bar chart: Revenue CAGR comparison ---
chart = BarChart()
chart.title = "Avg YoY Revenue Growth % by Company (10-Year)"
chart.y_axis.title = "Avg YoY Growth %"
chart.x_axis.title = "Company"
data = Reference(ws3, min_col=7, min_row=c_start, max_row=c_start + len(companies))
cats = Reference(ws3, min_col=1, min_row=c_start + 1, max_row=c_start + len(companies))
chart.add_data(data, titles_from_data=True)
chart.set_categories(cats)
chart.width = 14
chart.height = 8
ws3.add_chart(chart, "A10")

# --- Line chart: Revenue trend over time (from Raw Data) ---
ws4 = wb.create_sheet("Revenue Trend Chart")
ws4["A1"] = "Sales trend pivoted by FY for charting"
pivot = df.pivot(index="FY", columns="Company", values="Sales_Cr")[companies].reset_index()
for j, h in enumerate(["FY"] + companies, start=1):
    c = ws4.cell(row=3, column=j, value=h)
    c.font = HEADER_FONT
    c.fill = HEADER_FILL
for i, row in pivot.iterrows():
    for j, h in enumerate(["FY"] + companies, start=1):
        val = row[h]
        ws4.cell(row=4 + i, column=j, value=(None if pd.isna(val) else val))

line = LineChart()
line.title = "Revenue Trend (Rs Cr) FY2016–FY2026"
line.y_axis.title = "Revenue (Rs Cr)"
line.x_axis.title = "FY"
data = Reference(ws4, min_col=2, max_col=5, min_row=3, max_row=3 + len(pivot))
cats = Reference(ws4, min_col=1, min_row=4, max_row=3 + len(pivot))
line.add_data(data, titles_from_data=True)
line.set_categories(cats)
line.width = 20
line.height = 10
ws4.add_chart(line, "H3")
for j in range(1, 6):
    ws4.column_dimensions[get_column_letter(j)].width = 14

wb.save("IT_Sector_Financial_Dashboard.xlsx")
print("Workbook saved.")
