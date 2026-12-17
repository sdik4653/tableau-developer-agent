# Tableau Order of Operations

Every unexpected number in Tableau (`FIXED` ignoring a filter, `Top 10` returning only 3 items, `% of Total` changing to `100%` when filtered, or `LOOKUP` losing January's YoY value) comes from the **Order of Operations**.

## The Pipeline (Top = Runs First, Bottom = Runs Last)

```text
1. Extract Filters                ── rows excluded when .hyper is built
2. Data Source Filters            ── global row filter across entire workbook (great for RLS!)
3. Context Filters  (gray pill)   ── creates temp scope before FIXED LODs & Top N
   ├── Sets (Conditional / Top N)
   ├── Top N Dimension Filters
   └── FIXED { ... } LODs
4. Dimension Filters (blue pill)  ── standard categorical / date-range filters
   ├── INCLUDE { ... } / EXCLUDE { ... } LODs
   └── Data Blending
5. Measure Filters   (green pill) ── e.g. SUM([Sales]) > 1000
   ├── Forecasts, Clusters, Totals
   └── Table Calculations (WINDOW_*, RUNNING_*, LOOKUP, RANK, % of Total)
6. Table Calc Filters             ── hides marks from display WITHOUT removing underlying rows!
   └── Trend Lines & Reference Lines
```

## The 4 Classic Traps & Fixes

### Trap 1: "`{ FIXED : ... }` ignores my dashboard filters!"
- **Why:** `FIXED` runs at stage **3**, *before* standard Dimension Filters (stage **4**).
- **Fix A (usually best):** Right-click the dimension filter pill on the Filters shelf → **Add to Context** (pill turns **gray** and moves above stage 3).
- **Fix B:** Add the filtered dimension into the `FIXED` declaration (`{ FIXED [Region] : ... }`) or switch to `EXCLUDE` (runs at stage 4, after dimension filters).

### Trap 2: "`Top 10 Products by Sales` only shows 3 products when I filter to a Region!"
- **Why:** Top N filters run at stage **3** (global Top 10 across *all* regions), and then `[Region] = "South"` filters those 10 down to whichever 3 happen to be in the South.
- **Fix A:** Right-click `[Region]` on Filters → **Add to Context** (now Top 10 computes *within* South).
- **Fix B (when you want Top N *per pane*, e.g. Top 5 inside every Region simultaneously):** Filter on `RANK(SUM([Sales])) <= 5` (Compute Using `[Product Name]`), which runs at stage **6**.

### Trap 3: "Filtering to 2026 breaks my YoY % (`LOOKUP(SUM([Sales]), -12)` becomes NULL)!"
- **Why:** A Dimension Filter (`YEAR([Order Date]) = 2026`, stage **4**) strips 2025 rows before `LOOKUP` runs at stage **5**.
- **Fix A (LOD / conditional aggregation — cleanest for KPIs):** Don't filter `[Order Date]` on the sheet; use `[Max Date]` / parameter-driven CY & PY measures (`SUM(IF YEAR([Order Date]) = 2026 THEN [Sales] END)`).
- **Fix B (Table Calc Filter — keeps 2025 in calculation, hides it on screen):**
  ```tableau
  // Late Date Filter (keep on Filters = True)
  LOOKUP(MIN(YEAR([Order Date])), 0) = 2026
  ```

### Trap 4: "Filtering to one Category turns `% of Total` into `100%`!"
- **Why:** Standard `% of Total` (`SUM([Sales]) / TOTAL(SUM([Sales]))`) is a Table Calc (stage **5**), so `TOTAL` only sums what survived Dimension Filters (stage **4**).
- **Fix:** Replace the denominator with a `FIXED` LOD (stage **3**):
  ```tableau
  // % of Total (Unaffected by Category Filter)
  SUM([Sales]) / SUM({ FIXED : SUM([Sales]) })
  ```
  (Add date/region filters to **Context** if *those* filters *should* adjust the denominator, while keeping `[Category]` as a normal blue Dimension Filter!)
