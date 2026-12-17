# Dashboard status: Superstore_Sales

## Goals & audience
- Audience: _TBD_
- Key business questions: _TBD_
- KPIs: _TBD_
- Device / size: _TBD_
- Tableau version & authoring (Desktop/Cloud): _TBD_

## Decisions log
| Date | Decision | Why |
|---|---|---|

## TODO
- [ ] _Add next steps here_

## Done
-

<!-- AUTO:START -->
## Auto-generated snapshot (2026-12-17 11:27)

# Workbook status: Superstore_Sales.twbx

| Item | Value |
|---|---|
| File | workbooks/Superstore_Sales.twbx |
| Packaged (.twbx) | True |
| Tableau XML version / build | 18.1 / 2024.3.0 (20243.24.1010.1014) |
| Data sources | 1 |
| Fields (incl. calcs) | 20 |
| Calculated fields | 4 |
| Parameters | 2 |
| Worksheets | 4 |
| Dashboards | 1 |
| Stories | 0 |
| Actions | 1 |


#### Calculated fields

| Calc | Data source | Type | Kind | Used by | Formula |
|---|---|---|---|---|---|
| Selected Metric | Superstore Orders | real | Row/Agg | sheet | `// Active metric driven by parameter CASE [Parameters].[Parameter 1] WHEN "Sales" THEN SUM([Sales]) WHEN "Profit" THEN SUM([Profit]) END` |
| Customer First Order | Superstore Orders | date | LOD | sheet | `// Acquisition cohort date { FIXED [Customer ID] : MIN([Order Date]) }` |
| Unused Test Calc | Superstore Orders | real | Row/Agg | UNUSED | `SUM([Sales]) * 1.05` |
| Profit Ratio | Superstore Orders | real | Row/Agg | UNUSED | `SUM([Profit]) / NULLIF(SUM([Sales]), 0)` |


#### Parameters

| Parameter | Type | Domain | Current | Values | Used |
|---|---|---|---|---|---|
| Select Metric | string | list | "Sales" | "Sales", "Profit" | ✓ |
| Unused Threshold | real | range | 100.0 | {'granularity': '10.0', 'max': '500.0', 'min': '0.0'} | UNUSED |


#### Worksheets

| Sheet | Marks | Columns | Rows | Marks card | Filters | Table calcs | On dashboard |
|---|---|---|---|---|---|---|---|
| KPI Summary | Text | - | - | text:SUM(Sales), text:SUM(Profit) | - | 0 | ✓ |
| Sales by Category | Bar | AGG(Selected Metric) | Category | color:Category | Region | 0 | ✓ |
| Monthly Trend | Line | MONTH(c)(Order Date) | SUM(Sales) | - | - | 0 | ✓ |
| Segment Breakdown | Automatic | - | Segment | - | - | 0 | no |


#### Dashboards

### Sales Overview

| Property | Value |
|---|---|
| Size | fixed 1366x768 |
| Sheets | KPI Summary, Sales by Category, Monthly Trend |
| Filter controls | Region [dropdown, relevant] |
| Parameter controls | Select Metric |
| Zone types | filter=1, layout-basic=1, paramctrl=1, text=1, worksheet=3 |
| Floating objects | 0 |
| Text objects | Superstore Sales Overview |
| Device layouts | none |


#### Structural issues

- **Low** – Calc **Unused Test Calc** (Superstore Orders) is not used by any sheet or calc
- **Low** – Calc **Profit Ratio** (Superstore Orders) is not used by any sheet or calc
- **Low** – Parameter **Unused Threshold** is not referenced by any calc, sheet or control
- **Info** – Worksheet **Segment Breakdown** is not placed on any dashboard


_Run `audit_performance.py` for performance, design and usability checks._

<!-- AUTO:END -->
