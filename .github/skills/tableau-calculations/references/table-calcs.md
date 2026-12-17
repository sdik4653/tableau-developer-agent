# Table Calculations Guide

Table calculations run **locally in Tableau on the aggregated query results** (stage 5 of Order of Operations). Their result depends completely on **Compute Using** (Addressing vs. Partitioning).

## Mental Model for `Edit Table Calculation → Specific Dimensions`

Read the checkboxes literally as a sentence:
- **Checked** = **Addressing** (*"Calculate moving along / across each..."*)
- **Unchecked** = **Partitioning** (*"Restart from scratch for every..."*)

Example: Sheet has `YEAR([Order Date])`, `MONTH([Order Date])`, and `[Category]`.
- Want **Running YTD Sales within each Year and Category**?
  - **Check:** `Month of Order Date` (walk month by month)
  - **Uncheck:** `Year of Order Date`, `Category` (restart every new Year and every Category!)
- Want **% of Total Category share inside each Month**?
  - **Check:** `Category` (sum across categories)
  - **Uncheck:** `Year of Order Date`, `Month of Order Date` (each month totals 100%!)

---

## Core Table Calc Recipes

### 1. Period-over-Period Growth (`LOOKUP`)
```tableau
// [MoM Sales %] — Compute Using: Date dimension
(SUM([Sales]) - LOOKUP(SUM([Sales]), -1))
/
ABS(NULLIF(LOOKUP(SUM([Sales]), -1), 0))

// [YoY Monthly Sales %] — On a monthly continuous axis (12 steps back)
// Note: Right-click Date pill -> Show Missing Values if any month can have 0 rows!
(SUM([Sales]) - LOOKUP(SUM([Sales]), -12))
/
ABS(NULLIF(LOOKUP(SUM([Sales]), -12), 0))
```

### 2. Moving Average (`WINDOW_AVG`) with Full-Window Guard
```tableau
// [3-Month Moving Avg] — Returns NULL for first 2 months unless enough prior points exist
IF INDEX() >= 3 THEN
    WINDOW_AVG(SUM([Sales]), -2, 0)
END
```
(Without `IF INDEX() >= 3`, month 1 averages 1 month and month 2 averages 2 months, which can mislead stakeholders. Omit the `IF` if partial warm-up windows are acceptable.)

### 3. Cumulative Running Total & Pareto %
```tableau
// [Cumulative Sales]
RUNNING_SUM(SUM([Sales]))

// [Cumulative % of Total]
RUNNING_SUM(SUM([Sales])) / TOTAL(SUM([Sales]))
```

### 4. Ranking Variants (`RANK` vs `RANK_UNIQUE` vs `RANK_DENSE`)
- `RANK(SUM([Sales]))` → `1, 2, 2, 4` (competition rank)
- `RANK_DENSE(SUM([Sales]))` → `1, 2, 2, 3` (no gaps)
- `RANK_UNIQUE(SUM([Sales]))` → `1, 2, 3, 4` (breaks ties deterministically — **best for Top N bars & bump charts** so ties never overlap on the same row!)

### 5. First / Last Point Highlighting (Sparkline Min / Max / End Dots)
```tableau
// [Sparkline Endpoints & Extrema]
IF LAST() = 0
   OR SUM([Sales]) = WINDOW_MAX(SUM([Sales]))
   OR SUM([Sales]) = WINDOW_MIN(SUM([Sales]))
THEN SUM([Sales])
END
```

### 6. Compound Growth / Iterative State (`PREVIOUS_VALUE`)
Unlike `LOOKUP(expr, -1)` (which looks at the previous row's *input*), `PREVIOUS_VALUE(seed)` feeds back the calculation's *own previous output* — Tableau's `reduce` loop!
```tableau
// [Indexed Growth (Base = 100)]
100 * SUM([Sales]) / LOOKUP(SUM([Sales]), FIRST())

// [Concatenated Top Sub-Categories List in Tooltip]
// Put [Sub-Category] on Detail; filter to LAST() = 0 to keep final string
IF FIRST() = 0 THEN ATTR([Sub-Category])
ELSE PREVIOUS_VALUE("") + ", " + ATTR([Sub-Category])
END
```

### 7. Z-Score Anomaly Detection
```tableau
// [Sales Z-Score] — Compute Using: Date
(SUM([Sales]) - WINDOW_AVG(SUM([Sales])))
/
NULLIF(WINDOW_STDEV(SUM([Sales])), 0)
```
Flag outliers with `ABS([Sales Z-Score]) > 2`.

### 8. Late Filtering (Hide Marks Without Breaking Prior-Period Lookups)
```tableau
// [Keep Display Window] — Put on Filters shelf = True
LOOKUP(MIN(DATETRUNC('month', [Order Date])), 0) >= [Start Month Param]
```
Because `LOOKUP(..., 0)` is a Table Calc Filter (stage 6), prior months stay in memory for `WINDOW_AVG` and `LOOKUP(..., -12)`!
