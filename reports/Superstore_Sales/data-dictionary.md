# Data dictionary – Superstore_Sales


## Superstore Orders

| Field | Kind | Type | Role | Formula / details | Comment | Used in |
|---|---|---|---|---|---|---|
| Category | data | string |  |  |  | Sales by Category |
| Customer ID | data | string |  |  |  |  |
| Discount | data | real |  |  |  |  |
| Legacy_System | data | string |  |  |  |  |
| Notes | data | string |  |  |  |  |
| Order Date | data | date |  |  |  | Monthly Trend |
| Order ID | data | string |  |  |  |  |
| Postal Code | data | string |  |  |  |  |
| Profit | data | real | measure |  |  | KPI Summary |
| Quantity | data | integer |  |  |  |  |
| Region | data | string |  |  |  | Sales by Category |
| Row ID | data | integer | dimension |  |  |  |
| Sales | data | real | measure |  |  | KPI Summary, Monthly Trend |
| Segment | data | string |  |  |  | Segment Breakdown |
| State | data | string |  |  |  |  |
| Sub-Category | data | string |  |  |  |  |
| Customer First Order | calculation | date | dimension | `// Acquisition cohort date { FIXED [Customer ID] : MIN([Order Date]) }` |  | Monthly Trend |
| Profit Ratio | calculation | real | measure | `SUM([Profit]) / NULLIF(SUM([Sales]), 0)` | Net profit margin (%) |  |
| Selected Metric | calculation | real | measure | `// Active metric driven by parameter CASE [Select Metric] WHEN "Sales" THEN SUM([Sales]) WHEN "Profit" THEN SUM([Profit]) END` |  | Sales by Category |
| Unused Test Calc | calculation | real | measure | `SUM([Sales]) * 1.05` |  |  |

## Parameters

| Field | Kind | Type | Role | Formula / details | Comment | Used in |
|---|---|---|---|---|---|---|
| Select Metric | parameter | string |  | domain=list; current="Sales"; values="Sales", "Profit" |  | ✓ |
| Unused Threshold | parameter | real |  | domain=range; current=100.0; values= |  |  |