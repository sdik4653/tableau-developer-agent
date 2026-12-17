# Tableau Calculation Functions & Idioms

Paste-ready building blocks. Always anchor relative date metrics to `{ FIXED : MAX([Order Date]) }` (the latest date in the dataset) rather than `TODAY()` unless the data updates live to today!

---

## 1. Date & Period Comparisons (YTD, PYTD, MTD, Rolling N Days)

```tableau
// [Max Date] — Dataset anchor date (avoids empty YTD when viewing historical data)
{ FIXED : MAX([Order Date]) }

// [Is YTD] — Current year up to Max Date
[Order Date] >= DATETRUNC('year', [Max Date])
AND [Order Date] <= [Max Date]

// [Is PYTD] — Exact same day-of-year window in Prior Year (apples-to-apples!)
[Order Date] >= DATEADD('year', -1, DATETRUNC('year', [Max Date]))
AND [Order Date] <= DATEADD('year', -1, [Max Date])

// [Sales YTD]
SUM(IF [Is YTD] THEN [Sales] END)

// [Sales PYTD]
SUM(IF [Is PYTD] THEN [Sales] END)

// [Sales YoY %]
([Sales YTD] - [Sales PYTD]) / ABS(NULLIF([Sales PYTD], 0))
```
> Why `ABS(NULLIF([Prior], 0))`? When prior profit is negative (e.g. `-$10K → +$5K`), dividing by `-$10K` yields `-150%` instead of `+150%`. `ABS` fixes the sign on negative baselines!

### MTD, Prior Month-to-Date, and Rolling N Days
```tableau
// [Is MTD]
[Order Date] >= DATETRUNC('month', [Max Date]) AND [Order Date] <= [Max Date]

// [Is PMTD] (Same day-of-month cutoff in prior month)
[Order Date] >= DATEADD('month', -1, DATETRUNC('month', [Max Date]))
AND [Order Date] <= DATEADD('month', -1, [Max Date])

// [Rolling 30d Sales]
SUM(IF [Order Date] > DATEADD('day', -30, [Max Date]) AND [Order Date] <= [Max Date] THEN [Sales] END)
```

### Fiscal Year Offset (e.g. Fiscal Year Starts April 1 or July 1)
When `Default Properties → Fiscal Year Start` isn't usable inside calculated fields (Tableau's `YEAR()` and `DATETRUNC('year', ...)` always use calendar Jan 1 inside formulas!):
```tableau
// [Fiscal Date Shifted] — For FY starting April (month 4), add +9 months (13 - 4)
// Example: April 2026 + 9 months = Jan 2027 -> FY 2027 (or subtract 3 months if April 2026 = FY 2026)
DATEADD('month', -3, [Order Date])

// [Fiscal Year] (April 2026 – March 2027 = FY26)
YEAR(DATEADD('month', -3, [Order Date]))

// [Fiscal Quarter]
"FQ" + STR(DATEPART('quarter', DATEADD('month', -3, [Order Date])))
```

---

## 2. Safe Division, NULLs & Conditional Aggregation

```tableau
// Safe Ratio (returns NULL when denominator is 0, avoiding distorted averages)
SUM([Profit]) / NULLIF(SUM([Sales]), 0)

// Safe Ratio forced to 0 when denominator is 0
ZN(SUM([Profit]) / NULLIF(SUM([Sales]), 0))

// Replace NULL dimension label cleanly
IFNULL([Segment], "Unassigned")

// Conditional distinct count (push IF inside COUNTD!)
COUNTD(IF [Profit] < 0 THEN [Order ID] END)
```

---

## 3. Dynamic Date Granularity Parameter
Parameter `[Date Granularity]` (`String` list: `"day"`, `"week"`, `"month"`, `"quarter"`, `"year"`):
```tableau
// [Dynamic Period Date] — Use as Continuous Exact Date on Columns
CASE [Date Granularity]
WHEN "day"     THEN DATETRUNC('day', [Order Date])
WHEN "week"    THEN DATETRUNC('week', [Order Date])
WHEN "month"   THEN DATETRUNC('month', [Order Date])
WHEN "quarter" THEN DATETRUNC('quarter', [Order Date])
WHEN "year"    THEN DATETRUNC('year', [Order Date])
END
```

---

## 4. Dynamic Number Formatting (Mixed `$`, `%`, `#` in One Measure)
When a single sheet swaps between currency, integer, and percentage via `[Select Metric]`, avoid slow `STR(ROUND(...))` string formatting on axes! Instead:
1. Keep `[Selected Metric]` numeric on Rows/Columns so axes and sorting stay fast and accurate.
2. Create **three mutually exclusive label calcs** placed side-by-side in **Tooltip / Label**, each using Tableau's native fast `Default Number Format`:
   ```tableau
   // [Metric Label $]  (Format: $#,##0)
   IF [Select Metric] IN ("Sales", "Profit") THEN [Selected Metric] END

   // [Metric Label %]  (Format: 0.0%)
   IF [Select Metric] = "Profit Ratio" THEN [Selected Metric] END

   // [Metric Label #]  (Format: #,##0)
   IF [Select Metric] = "Orders" THEN [Selected Metric] END
   ```
   In Label/Tooltip place: `<AGG(Metric Label $)><AGG(Metric Label %)><AGG(Metric Label #)>`. Only the active one renders!

---

## 5. Performance Rules for Functions
- **`CASE [Field] WHEN ...` > `IF [Field] = ... ELSEIF ...`** when testing equality on a single field.
- **Booleans > Strings:** Return `TRUE`/`FALSE` (`[Sales] > 1000`) rather than `"Above"`/`"Below"`, then edit aliases (`Right-click pill → Aliases`) for display labels!
- **`IN` operator (2020.3+):** `[State] IN ("CA", "NY", "TX")` is cleaner and faster than `OR` chains.
- **Avoid `ATTR()` as a crutch:** `ATTR([Dim])` runs `IF MIN([Dim]) = MAX([Dim]) THEN MIN([Dim]) ELSE "*" END` (two aggregations!). Use `MIN([Dim])` when you know the grain already has one value.
