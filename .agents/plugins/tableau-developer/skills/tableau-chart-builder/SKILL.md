---
name: tableau-chart-builder
description: >-
  Recommends the right Tableau chart type for an analytical question and provides
  exact, click-by-click Tableau Desktop / Cloud build instructions (Rows, Columns,
  Marks card, dual-axis sync, table calculations, reference lines, formatting)
  for standard and advanced charts (BANs, bullet, waterfall, Pareto, bump,
  sparklines, dumbbell, lollipop, heatmap, calendar, box plot, hex map, small
  multiples). Use when the user asks what chart to use or how to build a chart in Tableau.
---

# Tableau Chart Builder

Turn an analytical question into the clearest visual encoding, then give exact shelf-by-shelf build instructions using the user's real `[Field Captions]`.

## References (Load on Demand)

- [chart-chooser.md](./references/chart-chooser.md) — Maps analytical intent (comparison, trend, part-to-whole, distribution, correlation, geospatial, flow) and cardinality to the best chart and common anti-patterns to avoid.
- [chart-recipes.md](./references/chart-recipes.md) — 25+ step-by-step Tableau recipes (BANs, bullet, waterfall, Pareto, bump, sparklines, YoY combo, dumbbell, lollipop, highlight table, calendar heatmap, histogram, box-and-whisker, jittered strip plot, diverging bar, small multiples/trellis, Gantt, dual-axis map, hex tile map).

## Procedure

1. **Ground in the workbook:** If a workbook exists in `workbooks/`, inspect its fields first (`tableau-workbook-inspector`) so every pill name, data type, and aggregation matches the workbook. Do not invent field names.
2. **Choose the chart:** Consult [chart-chooser.md](./references/chart-chooser.md). Offer 1–3 chart options with brief trade-offs and recommend one.
   - Prefer sorted horizontal bars over pies/donuts (> 3 slices), packed bubbles, or treemaps when accurate comparison matters.
   - Watch mark count: avoid plotting > 10,000 raw marks without filtering, binning, or aggregating.
3. **Give exact Tableau UI build steps:** Consult [chart-recipes.md](./references/chart-recipes.md) for non-trivial charts and write numbered steps specifying:
   - **Pill type & color:** Discrete (**blue**, headers) vs. Continuous (**green**, axes), and exact date truncation (`DATETRUNC('month', [Order Date])` continuous vs. `MONTH([Order Date])` discrete).
   - **Shelves:** Exact pills on **Columns**, **Rows**, and **Filters**.
   - **Marks card:** Mark type (`Bar`, `Line`, `Area`, `Circle`, `Shape`, `Gantt Bar`, `Polygon`, `Text`) and which pills go on **Color**, **Size**, **Label**, **Detail**, **Tooltip**, and **Path**.
   - **Dual axis / Reference lines / Table calcs:** Remind the user to right-click the secondary axis → **Synchronize Axis** whenever units match, and state exact **Edit Table Calculation → Compute Using** settings.
   - **Clean-up formatting:** Gridlines, zero lines, axis titles, sort order, and direct labeling vs. legends.
   - **Web Authoring differences:** Note where Tableau Cloud / Server web authoring differs from Desktop if relevant (e.g. Format pane location).
4. **Pair with calculations:** If the chart needs helper calculated fields (e.g., `-SUM([Profit])` for waterfall Gantt size, `INDEX()` row/column grid for small multiples, or YoY delta arrows for BANs), lint them with `tableau-calculations` and offer to add them to the workbook via `edit_workbook.py add-calc`.
