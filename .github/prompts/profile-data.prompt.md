---
description: "Profile a CSV, TSV, Excel, or .hyper dataset for row grain, candidate keys, nulls, cardinality, and Tableau extract/performance optimizations"
agent: "Tableau Developer"
argument-hint: "[data file in data/, e.g. data/superstore_orders.csv]"
---

Profile the target dataset using the `tableau-data-performance` skill:

1. Run `profile_data.py <data-file>` (pass `--workbook <wb>` if a matching workbook exists in `workbooks/`, and use `uv run --with openpyxl` for `.xlsx` or `uv run --with tableauhyperapi` for `.hyper`).
2. Explain clearly:
   - Exact **row grain** (what 1 row represents and candidate primary/composite keys — critical for `SUM` vs. `COUNTD` and avoiding join fan-out)
   - Data type traps (leading-zero codes like Postal Codes, date formats, high-NULL or single-value columns)
   - High-cardinality dimensions to avoid as standard dropdown quick filters
   - Columns unused by the workbook that can be hidden to shrink `.hyper` extracts, plus data-modeling recommendations (Relationships vs. Joins vs. Extracts).
