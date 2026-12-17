---
name: tableau-calculations
description: >-
  Writes, explains, debugs, and lints Tableau calculated fields: row-level vs.
  aggregate formulas, logical/string/date math, Level of Detail (FIXED, INCLUDE,
  EXCLUDE) expressions, table calculations (with exact Compute Using settings),
  dynamic parameters, and Tableau's Order of Operations. Includes lint_calc.py
  to validate syntax, field names, aggregate mixing, and slow patterns. Use whenever
  the user asks to create, fix, optimize, or explain a Tableau calculation or parameter.
---

# Tableau Calculations

Write clean, paste-ready Tableau formulas with `//` comments, validate them with `lint_calc.py`, and explain any Order of Operations or `Compute Using` requirements clearly.

## Linter Script

Always lint formulas before giving them to the user or inserting them into a workbook:

```bash
# Lint a candidate formula against the actual fields & parameters in a workbook
python3 .agents/plugins/tableau-developer/skills/tableau-calculations/scripts/lint_calc.py \
  --formula '// Profit Ratio\nSUM([Profit]) / ZN(NULLIF(SUM([Sales]), 0))' \
  --workbook workbooks/<file>.twbx

# Lint every calculated field already inside a workbook
python3 .agents/plugins/tableau-developer/skills/tableau-calculations/scripts/lint_calc.py \
  --workbook workbooks/<file>.twbx --all
```

Script: [lint_calc.py](./scripts/lint_calc.py)

## References (Load on Demand)

- [order-of-operations.md](./references/order-of-operations.md) — Tableau's 10-stage query pipeline (why `FIXED` ignores dimension filters, why `Top N` misfires without Context, how to filter table calcs without losing prior months).
- [functions.md](./references/functions.md) — Quick reference & copy-paste idioms for date math (YTD, MTD, PYTD, rolling N days, fiscal years), safe division, NULL handling, regex/strings, and dynamic number formatting.
- [lod-patterns.md](./references/lod-patterns.md) — 12 core `FIXED`, `INCLUDE`, and `EXCLUDE` patterns (customer cohort acquisition, repeat purchase, % of category unaffected by filters, deduplicating fan-out joins, current/max date anchor).
- [table-calcs.md](./references/table-calcs.md) — `LOOKUP`, `PREVIOUS_VALUE`, `WINDOW_*`, `RUNNING_*`, `RANK*`, `INDEX`, `FIRST`/`LAST`, and how to translate UI **Specific Dimensions** checkboxes into addressing vs. partitioning.

## Authoring Rules

1. **Inspect field names first:** Never guess field captions. If a workbook is present, inspect it (`tableau-workbook-inspector`) and pass `--workbook` to `lint_calc.py`.
2. **Comment every calculation:** Start every fenced calculation block with `// <Calc Name> — <one-line business meaning>` so the comment travels into Tableau.
3. **Never mix row-level and aggregate expressions:**
   - Wrong: `IF [Region] = "West" THEN SUM([Sales]) END` (`Cannot mix aggregate and non-aggregate`).
   - Right (push condition inside aggregation — fastest!): `SUM(IF [Region] = "West" THEN [Sales] END)`.
4. **Guard division by zero & NULLs:** Prefer `SUM([Numerator]) / NULLIF(SUM([Denominator]), 0)` (returns `NULL` cleanly instead of blowing up) and wrap in `ZN(...)` only when `0%` is business-true rather than missing.
5. **Prefer native types over strings in hot loops:** Avoid `STR()`, `DATEPARSE()`, and chained `CONTAINS()` inside large live queries; use `DATETRUNC`, integer math, `CASE`, or booleans.
6. **Always specify side settings:**
   - **Default Number Format** (e.g. `0.0%`, `$#,##0;-$#,##0`, `▲ 0.0%;▼ 0.0%;0.0%`).
   - **Order of Operations impact** if using `FIXED` or `Top N` ("Right-click your `[Region]` filter → **Add to Context** if you want it to filter this `FIXED` LOD").
   - **Table Calculation addressing** ("Right-click pill → **Edit Table Calculation → Specific Dimensions** → check `[Month of Order Date]`, leave `[Category]` unchecked").
7. **Offer direct insertion:** When appropriate, offer to add or update the validated calc directly via `tableau-dev-toolkit/scripts/edit_workbook.py add-calc` (reminding the user to close the workbook in Tableau first).
