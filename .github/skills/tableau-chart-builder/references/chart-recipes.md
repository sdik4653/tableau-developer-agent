# Tableau Chart Recipes (25+ Patterns)

Replace example field names (`[Order Date]`, `[Sales]`, `[Profit]`, `[Category]`, `[Target]`) with exact captions from the user's inspected workbook.

---

## 1. KPI BAN Card (Headline + ▲/▼ YoY Delta)
1. Create `[Sales CY]`, `[Sales PY]`, `[Sales YoY %]` (see `tableau-calculations`).
2. Create two sign-split calcs so positive and negative deltas can be colored independently inside **Label**:
   ```tableau
   // Sales YoY Up
   IF [Sales YoY %] >= 0 THEN [Sales YoY %] END

   // Sales YoY Down
   IF [Sales YoY %] < 0 THEN [Sales YoY %] END
   ```
   Format `[Sales YoY Up]` as `▲ 0.0%` and `[Sales YoY Down]` as `▼ 0.0%`.
3. Set Marks type to **Text** (or **Shape** / transparent polygon for click-filtering without blue highlight).
4. Drag `[Sales CY]`, `[Sales YoY Up]`, and `[Sales YoY Down]` onto **Text** on the Marks card.
5. Click **Text → `...`** to edit label:
   - Line 1 (10pt bold uppercase muted `#666666`): `TOTAL SALES`
   - Line 2 (26–32pt bold `#1F2937`): `<AGG(Sales CY)>`
   - Line 3 (11pt): `<AGG(Sales YoY Up)>` (colored `#15803D`)`<AGG(Sales YoY Down)>` (colored `#B91C1C`) ` vs. PY` (colored `#6B7280`) — place the Up and Down tokens side-by-side with no space; only one evaluates non-NULL!
6. Right-click sheet → **Format → Borders / Shading**: remove row/column dividers, set alignment Center/Middle, Fit → **Entire View**.

## 2. KPI Card with Sparkline + End-Point Dot
1. **Columns:** Continuous `DATETRUNC('month', [Order Date])` (green).
2. **Rows:** `SUM([Sales])` and a second pill `IF LAST() = 0 THEN SUM([Sales]) END` (`[Latest Month Sales]`).
3. Right-click the second pill → **Dual Axis**; right-click right axis → **Synchronize Axis**; uncheck **Show Header** on both axes.
4. Marks card:
   - First mark (`SUM(Sales)`): **Area** (15% opacity) or **Line** (2px).
   - Second mark (`Latest Month Sales`): **Circle**, slightly larger, bold accent color, **Label** = Show mark labels (`Most Recent`).
5. Format → Grid Lines / Zero Lines / Axis Rulers → **None**. Pair beneath or beside Recipe #1 in a container.

## 3. Sorted Horizontal Bar with Inline % of Total
1. **Columns:** `SUM([Sales])`. **Rows:** `[Sub-Category]`.
2. Click the descending **Sort** icon on the toolbar (or right-click `[Sub-Category]` → Sort → By Field → `Sales`, Sum, Descending).
3. Drag `SUM([Sales])` to **Label**, plus a second `SUM([Sales])` to **Label** → right-click it → **Quick Table Calculation → Percent of Total** (`Compute Using: Table (down)`).
4. Edit **Label**: `<SUM(Sales)>  (<% of Total SUM(Sales)>)`, right-aligned outside bar. Uncheck **Show Header** on the bottom axis and turn off vertical gridlines.

## 4. Bullet Chart (Actual vs. Target + Threshold Bands)
1. **Columns:** `SUM([Sales])` (Actual). **Rows:** `[Category]`.
2. Drag `SUM([Target])` onto **Detail** on the Marks card (critical so the Analytics pane can see it!).
3. Open **Analytics** tab → drag **Reference Line** → drop onto **Cell** for `SUM(Sales)`:
   - Line: Value = `SUM(Target)`, Average/Sum, solid dark line (2–3px), Label = None.
4. Drag **Reference Distribution** → drop onto **Cell**:
   - Computation: **Percentages** → `60, 80` of `SUM(Target)`, Fill = **Below** / neutral grays (`#E5E7EB`, `#F3F4F6`), check **Fill below**.
5. Optional: color the bar by `SUM([Sales]) >= SUM([Target])` (2-color blue vs. amber).

## 5. Lollipop Chart
1. **Columns:** `SUM([Sales])` and a second `SUM([Sales])`. **Rows:** `[Sub-Category]` (sorted descending).
2. Right-click second `SUM([Sales])` → **Dual Axis** → right-click secondary axis → **Synchronize Axis** → uncheck **Show Header** on top axis.
3. First Marks card: **Bar**, click **Size** and drag slider very thin (stick).
4. Second Marks card: **Circle**, increase **Size** (candy), optionally show value inside or to the right via **Label**.

## 6. Dumbbell Plot (Change Between Two Periods / Groups)
1. Filter `[Order Date]` to the two comparison years (e.g. `2025` and `2026`).
2. **Columns:** `SUM([Sales])` and a second `SUM([Sales])`. **Rows:** `[Category]`.
3. Right-click second `SUM([Sales])` → **Dual Axis** → **Synchronize Axis**.
4. First Marks card (`Line` connecting the two ends): Mark = **Line**, drag `YEAR([Order Date])` to **Path**, neutral gray `#9CA3AF`.
5. Second Marks card (`Dots`): Mark = **Circle**, drag `YEAR([Order Date])` to **Color** (muted gray for prior year, bold brand color for current year), increase **Size**.

## 7. Slope Chart (Two-Point Rank or Value Shift)
1. Filter `YEAR([Order Date])` to two years (e.g., `2025`, `2026`).
2. **Columns:** Discrete `YEAR([Order Date])` (blue). **Rows:** `SUM([Sales])` (or `RANK(SUM([Sales]))` computed along `[Category]`, axis reversed if using rank!).
3. Marks = **Line**; drag `[Category]` to **Detail** and a highlight boolean (`[Category] = [Highlight Param]`) to **Color** & **Size**.
4. Click **Label** → check **Show mark labels** → Marks to Label: **Line Ends** (label both left & right ends with `<Category>: <SUM(Sales)>`), then hide the vertical axis.

## 8. Bump Chart (Rank Over Many Time Periods)
1. **Columns:** Continuous or discrete `QUARTER([Order Date])`.
2. Create `[Rank]`: `RANK(SUM([Sales]))`.
3. **Rows:** `[Rank]` twice → **Dual Axis** → **Synchronize Axis**. Right-click the vertical axis → **Edit Axis → Reversed** (so Rank 1 is at the top!).
4. Drag `[Category]` to **Detail** (and **Color**) on **All** Marks card.
5. Right-click **both** `[Rank]` pills → **Edit Table Calculation → Specific Dimensions → check `[Category]` only** (uncheck Date!).
6. First Marks card: **Line**. Second Marks card: **Circle** with `[Rank]` on **Label** centered inside the circle.

## 9. Waterfall Chart (Cumulative Running Total Bridge)
1. **Columns:** `[Sub-Category]` (sorted as desired). **Rows:** `SUM([Profit])` → right-click → **Quick Table Calculation → Running Total** (`Table (across)`).
2. Change Mark type to **Gantt Bar**.
3. Create helper calc `[Negative Profit]`: `-SUM([Profit])`. Drag `[Negative Profit]` to **Size** (draws the Gantt bar back down/up to the prior running total!).
4. Drag `SUM([Profit]) >= 0` (or `SUM([Profit])`) to **Color** (e.g. blue/green for positive contributions, orange/red for negative).
5. **Analysis → Totals → Show Row Grand Totals** to add the ending total bar on the right!

## 10. Pareto Chart (80/20 Cumulative Curve)
1. **Columns:** `[Customer ID]` or `[Product Name]`. Sort `[Product Name]` descending by `SUM([Sales])` (Field sort!).
2. Convert `[Product Name]` on **Columns** to `COUNTD([Product Name])`? Better for % X-axis:
   - Keep `[Product Name]` on **Detail** (sorted descending by `SUM([Sales])`!).
   - Put `[Pct of Items]` = `INDEX() / SIZE()` on **Columns** (Continuous, Compute Using: `[Product Name]`).
3. **Rows:**
   - Pill 1: `[Cum % Sales]` = `RUNNING_SUM(SUM([Sales])) / TOTAL(SUM([Sales]))` (Compute Using: `[Product Name]`), Mark = **Line**.
   - Optional Pill 2 (if few categories, e.g. 20 sub-categories): Discrete `[Sub-Category]` on Columns, `SUM([Sales])` (**Bar**) + `[Cum % Sales]` (**Line**) as Dual Axis (do NOT synchronize `$` and `%`).
4. Add constant **Reference Lines** at `0.8` (80% of Sales) on Y and `0.2` (20% of items) on X.

## 11. YoY Bar + Line Dual-Axis Combo
1. **Columns:** Continuous `DATETRUNC('month', [Order Date])`.
2. **Rows:** `SUM([Sales])` and `[Profit Ratio]` (`SUM([Profit]) / SUM([Sales])`).
3. Right-click `[Profit Ratio]` → **Dual Axis** (do **not** synchronize axes — units are `$` vs `%`).
4. Marks card 1 (`SUM(Sales)`): **Bar**, light/muted slate `#CBD5E1` so the line pops.
5. Marks card 2 (`Profit Ratio`): **Line** with markers, bold accent `#2563EB`, 2.5px. Clearly title both left and right axes in matching colors.

## 12. Diverging Bar (+/- Variance or Survey Likert)
- **Simple +/- Variance:** Put `[Profit]` (or `[Sales vs Target]`) on **Columns**, `[Sub-Category]` on **Rows**, sort descending, color by `SUM([Profit]) >= 0` (stepped 2-color palette), add bold 0-line.
- **Survey Likert (centered neutral):**
  - Negative side calc: `- (SUM([Strongly Disagree]) + SUM([Disagree]) + 0.5 * SUM([Neutral])) / SUM([Responses])`
  - Gantt start + stacked widths via `Measure Names` / `Measure Values` on Size, or place negative responses as negative % and positive responses as positive % around `0%`.

## 13. Highlight Table (Colored Matrix)
1. **Columns:** `MONTH([Order Date])` (discrete blue). **Rows:** `[Region]`, `[Category]`.
2. Drag `SUM([Profit Ratio])` to **Text** and also to **Color**.
3. Change Marks type from `Automatic` (`Text`) to **Square** — Tableau automatically fills the entire cell background and chooses contrasting black/white label text!
4. Add white cell borders (**Color → Border → White**) for crisp separation.

## 14. Calendar Heatmap (Daily Activity by Month)
1. Filter to 1 year (or put `MONTH([Order Date])` as small-multiple panels).
2. **Columns:** Discrete `WEEKDAY([Order Date])` (blue).
3. **Rows:** Discrete `MONTH([Order Date])`, then discrete `DATEPART('week', [Order Date])` (hide header on week number).
4. Marks = **Square**; `SUM([Sales])` on **Color**; `DAY([Order Date])` on **Label** (top-right corner alignment). Add white border on Color.

## 15. Histogram (With Dynamic Bin Size Parameter)
1. Create integer/float parameter `[Bin Size]` (e.g. default `50`, range `10..500`).
2. Right-click `[Sales]` (or an LOD `{FIXED [Order ID] : SUM([Sales])}` if binning order totals rather than row lines!) → **Create → Bins** → Size of bins = `[Bin Size]`.
3. **Columns:** `[Order Sales (bin)]` (Continuous green gives proper proportional gaps; Discrete blue gives equal-width slots — right-click axis/pill → **Show Missing Values**).
4. **Rows:** `COUNTD([Order ID])` or `CNT([Orders])`. Marks = **Bar**.

## 16. Box-and-Whisker Plot + Jittered Marks
1. **Columns:** `[Category]`. **Rows:** `SUM([Sales])`.
2. Drag `[Order ID]` (the entity grain you want distributed) to **Detail**; change Mark type to **Circle**, Size small, Color opacity `35%`.
3. Optional horizontal jitter: put `INDEX() % 25` (Compute Using `[Order ID]`) or `RANDOM()` (undocumented Desktop calc — works in extracts/live file sources, not all SQL DBs; portable alternative: `(ASCII(RIGHT(STR([Order ID]),1)) % 11) - 5`) on Columns alongside `[Category]`.
4. Open **Analytics** pane → drag **Box Plot** onto **Cell**. Right-click box plot → Edit → **Hide underlying marks (except outliers)** if too dense, or keep semi-transparent dots visible.

## 17. Scatter Plot with 4-Quadrant Reference Lines
1. **Columns:** `SUM([Sales])`. **Rows:** `[Profit Ratio]`.
2. Drag `[Customer Name]` (or `[Product Name]`) to **Detail**; `SUM([Quantity])` to **Size**; Mark = **Circle**, opacity `60%`, thin border.
3. **Analytics** tab → drag **Average Line** (or **Median with Quartiles**) to **Table** for **both** X and Y axes.
4. Color by quadrant calc:
   ```tableau
   // Customer Quadrant
   IF SUM([Sales]) >= WINDOW_MEDIAN(SUM([Sales])) AND [Profit Ratio] >= WINDOW_MEDIAN([Profit Ratio]) THEN "Stars (High Sales, High Margin)"
   ELSEIF SUM([Sales]) >= WINDOW_MEDIAN(SUM([Sales])) THEN "Volume Drivers (High Sales, Low Margin)"
   ELSEIF [Profit Ratio] >= WINDOW_MEDIAN([Profit Ratio]) THEN "Niche (Low Sales, High Margin)"
   ELSE "Review (Low Sales, Low Margin)"
   END
   ```
   (`Compute Using: [Customer Name]`).

## 18. Small Multiples / Trellis Grid (Auto-Wrapped Panels)
1. Suppose you want a mini line chart of `SUM([Sales])` by `DATETRUNC('month', [Order Date])` for each `[State]` in a wrapped grid of `N` columns (e.g. 5 columns):
   ```tableau
   // Panel Col (Discrete)
   (INDEX() - 1) % 5

   // Panel Row (Discrete)
   INT((INDEX() - 1) / 5)
   ```
2. Convert `[Panel Col]` and `[Panel Row]` to **Discrete**.
3. **Columns:** `[Panel Col]`, then Continuous `DATETRUNC('month', [Order Date])`.
4. **Rows:** `[Panel Row]`, then `SUM([Sales])`.
5. Drag `[State]` to **Detail** (sort `[State]` descending by `SUM([Sales])`).
6. Right-click **both** `[Panel Col]` and `[Panel Row]` → **Edit Table Calculation → Specific Dimensions → check `[State]` ONLY** (at the level of `[State]`). Hide headers on `[Panel Col]` and `[Panel Row]`.
7. To label each panel at the top-left, add a second dual-axis pill `WINDOW_MAX(SUM([Sales])) * 1.15` with `IF FIRST()=0 THEN ATTR([State]) END` on **Label**!

## 19. 100% Stacked Bar
1. **Columns:** `SUM([Sales])` → right-click → **Quick Table Calculation → Percent of Total** → **Compute Using: `[Segment]`** (or `Cell` / `Table (across)` matching orientation).
2. **Rows:** `[Region]`. **Color:** `[Segment]`. Fix axis range `0` to `1` (`0%` to `100%`).

## 20. Bar-in-Bar Chart (Current vs. Prior Year)
1. **Columns:** `SUM([Sales])`. **Rows:** `[Category]`. Filter `YEAR([Order Date])` to `2025` and `2026`.
2. Drag `YEAR([Order Date])` to **Color** AND to **Size** on the Marks card.
3. Top menu: **Analysis → Stack Marks → Off** (crucial — otherwise bars stack instead of overlapping from zero!).
4. Make `2025` wider & light gray (`#E5E7EB`) and `2026` narrower & bold blue (`#2563EB`) via the Size and Color legends.

## 21. Gantt Schedule / SLA Timeline
1. **Columns:** Continuous Exact Date `[Start Time]` (green). **Rows:** `[Task Name]` (sorted by `MIN([Start Time])` ascending).
2. Marks = **Gantt Bar**.
3. Create `[Duration (Days)]`:
   ```tableau
   // Duration in Days (Tableau date axes size Gantt bars in days)
   DATEDIFF('second', [Start Time], [End Time]) / 86400.0
   ```
4. Drag `[Duration (Days)]` to **Size**, `[Status]` to **Color**.

## 22. Dual-Axis Filled + Symbol Map
1. Double-click `[State]` (generates `Longitude (generated)` on Columns and `Latitude (generated)` on Rows).
2. Control/Command-drag `Latitude (generated)` on Rows to duplicate it.
3. First Marks card: **Map** (filled choropleth), put a *rate/ratio* like `[Profit Ratio]` on **Color**.
4. Second Marks card: **Circle**, drag `[City]` to **Detail**, `SUM([Sales])` to **Size**, dark contrasting outline on Color.
5. Right-click second `Latitude (generated)` → **Dual Axis**. Clean map background via **Map → Background Layers** (washout 50–80%, uncheck unused labels/roads).

## 23. US Hex Tile Map (Equal-Area States)
1. Relate/join a 51-row hex-grid lookup CSV (`State, Row, Col`) on `[State]`.
2. **Columns:** `AVG([Col])`. **Rows:** `AVG([Row])` (reverse Y-axis if Row 0 is northernmost).
3. Marks = **Shape** (custom hexagon PNG, or **Circle** / **Square**), `[State]` on **Detail**, `[State Abbr]` + metric on **Label** (centered), metric on **Color**, hide both axes and all gridlines.

## 24. Donut Chart (Use Only for 2–3 Slices / Single % Completion!)
1. **Rows:** Type `MIN(0)` twice → right-click second `MIN(0)` → **Dual Axis** → **Synchronize Axis** → hide headers & zero/grid lines.
2. First Marks card: **Pie**, `[Segment]` on **Color**, `SUM([Sales])` on **Angle**, increase **Size**.
3. Second Marks card: **Circle**, remove `[Segment]` from Color, set Color = white (matching dashboard background), smaller **Size** to punch out the center hole, put total `SUM([Sales])` (or `% Complete`) on **Label** aligned Middle/Center!

## 25. Parameter-Driven Metric Switcher Chart
1. Create String Parameter `[Select Metric]` with list values: `"Sales"`, `"Profit"`, `"Profit Ratio"`, `"Orders"`.
2. Create `[Selected Metric Value]`:
   ```tableau
   CASE [Select Metric]
   WHEN "Sales"        THEN SUM([Sales])
   WHEN "Profit"       THEN SUM([Profit])
   WHEN "Profit Ratio" THEN SUM([Profit]) / SUM([Sales])
   WHEN "Orders"       THEN COUNTD([Order ID])
   END
   ```
3. For dynamic `$` / `%` / `#` formatting on labels/tooltips, create prefix/suffix string calcs (e.g. `[Metric Prefix]`: `IF [Select Metric] IN ("Sales","Profit") THEN "$" ELSE "" END`, `[Metric Display]` scaling `* 100` for `%`) OR use **Dynamic Zone Visibility** (2022.3+) to swap 2–4 pre-formatted sheets cleanly!

## 26. Dynamic Reference Band (Mean ± 1 SD or Rolling Target)
1. Build any continuous trend chart (`DATETRUNC('day', [Order Date])` on Columns, `SUM([Sales])` on Rows).
2. **Analytics** tab → drag **Distribution Band** → **Table** → Computation: **Standard Deviation** → Factors `-1, 1` → symmetric soft fill (`#EFF6FF`), plus **Average Line** dashed. Marks outside the band immediately stand out as anomalies; color marks by `ABS(SUM([Sales]) - WINDOW_AVG(SUM([Sales]))) > WINDOW_STDEV(SUM([Sales]))`.
