# Tableau Chart Chooser

Select charts by the **primary analytical question**, number of categories, and audience literacy.

## Decision Matrix

| Analytical Question | Best Primary Chart | Good Alternatives | Avoid When... |
|---|---|---|---|
| **Headline KPI + vs. target / prior** | **BAN (Big Ass Number) + ▲/▼ delta + sparkline** | Bullet chart, KPI card with reference bar | Showing > 5 headline BANs in one row (dilutes hierarchy). |
| **Compare magnitude across categories** | **Sorted Horizontal Bar** | Lollipop (many categories, high values), Dot plot (non-zero baseline OK) | Using vertical bars with long category labels (forces rotated text). |
| **Actual vs. Target / Budget across items** | **Bullet Chart** | Bar + Reference Line per cell, Dumbbell (before vs. after) | Dual-axis clustered bars with > 8 categories (visual clutter). |
| **Change between two points in time** | **Dumbbell Plot** or **Slope Chart** | Diverging bar of %/absolute change | Slope chart with > 10 overlapping lines unless 1–2 are highlighted. |
| **Rank change over time** | **Bump Chart** (`RANK` over time) | Slope chart (2 periods only), Small multiples | > 12 series without a highlight parameter/action. |
| **Trend over continuous time** | **Line Chart** (continuous green date) | Area chart (single series or cumulative), Sparklines (many items) | Using bars for > 24 time periods or connecting discrete unordered categories with lines. |
| **Trend + volume together** | **Dual-Axis Bar + Line** (e.g. Sales bars + Margin % line) | Stacked vertical views sharing a time axis | Synchronizing axes that have different units (e.g. `$` vs. `%` — do NOT sync those; DO sync same-unit axes). |
| **Part-to-whole (static)** | **Sorted Bar with % of Total label** | Stacked Bar (2–4 segments), Donut/Pie ( strictly 2–3 slices, e.g. Yes/No) | Pie/Donut with > 3 slices, Stacked bar where middle segments must be compared accurately (use 100% stacked + small multiples instead). |
| **Part-to-whole over time** | **100% Stacked Bar / Area** (≤ 4 segments) | Small-multiple area/line charts per segment | Stacked area with > 5 volatile series (middle series distortion). |
| **Cumulative bridge (start → +/- drivers → end)** | **Waterfall Chart** (Gantt + `-Measure` on Size) | Bridge bar chart with totals | Categories aren't additive components of the total. |
| **80/20 concentration** | **Pareto Chart** (bars + cumulative % curve + 80% ref lines) | Cumulative distribution curve | Negative values exist in the measure (cumulative % breaks). |
| **Distribution of a single measure** | **Histogram** (binned continuous measure) | Box-and-Whisker, Jittered Strip / Raincloud | Using default bin size blindly — test 2–3 bin widths or expose a bin-size parameter. |
| **Compare distributions across groups** | **Box-and-Whisker + Jittered Marks** | Violin / ridgeline approx, Quantile dot plot | Audience isn't familiar with IQR/quartiles (add an explanatory subtitle or use median + P10/P90 band). |
| **Correlation between 2–3 measures** | **Scatter Plot** (+ Quadrant median/avg reference lines) | Hexbin / density mark (when > 2,000 overlapping points) | Overplotting tens of thousands of opaque circles (reduce opacity to 40–60% + border, or use `Density` mark). |
| **2-dimension matrix / seasonality** | **Highlight Table** (Text + Square on Color) | Calendar Heatmap (daily patterns), Dot matrix | Encoding > 2 measures in a single cell or using rainbow color palettes. |
| **Survey / sentiment / +/- variance** | **Diverging Stacked Bar** or **+/- Variance Bar** | Net-score lollipop | Neutral category isn't centered or split cleanly around zero. |
| **Schedules, durations, SLAs** | **Gantt Chart** (Start date + Duration in days on Size) | Timeline dot plot | Duration isn't converted to **days** (Tableau date axes measure Gantt size in days: `DATEDIFF('second',[Start],[End])/86400.0`). |
| **Geographic patterns** | **Choropleth (Filled Map)** for *rates/ratios*, **Symbol Map** for *counts/totals* | **Hex Tile Map** (equal-area states, avoids Alaska/RI size bias) | Filled map of raw counts (just maps population/land area) or map when exact rank matters more than spatial clustering (pair map with a bar chart!). |
| **Many panels across 2 dimensions** | **Small Multiples (Trellis Grid)** | Sparkline table | Unsynchronized y-axes across panels without clear warning. |

## Discrete (Blue) vs. Continuous (Green) Date Cheat Sheet

| Goal | Choice in Tableau | Pill Color | Behavior |
|---|---|---|---|
| Chronological timeline (`Jan 2024 → Dec 2026`) | Bottom section of right-click drag menu (`MONTH(Order Date)` / `DATETRUNC`) | **Green** (Continuous) | Draws a continuous date axis; missing months leave visible gaps. |
| Seasonality comparison (`All Januaries vs. All Februaries`, or YoY lines by month 1..12) | Top section of right-click drag menu (`MONTH(Order Date)` / `DATEPART`) | **Blue** (Discrete) | Draws column headers `January..December`; put `YEAR([Date])` on **Color** for YoY overlapping lines. |
| Exact table date column | `Exact Date` → convert to **Discrete** | **Blue** (Discrete) | Prints formatted date strings in rows without creating a timeline axis. |
