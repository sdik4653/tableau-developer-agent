---
description: "Write, explain, and lint a Tableau calculated field (Date/YoY, LOD, Table Calc, or Parameter switcher) and optionally add it to the workbook"
agent: "Tableau Developer"
argument-hint: "[desired calculation or formula to debug, e.g. 'YTD vs PYTD YoY %' or 'customer cohort retention LOD']"
---

Create, optimize, or debug the requested Tableau calculation using the `tableau-calculations` skill:

1. If a workbook exists in `workbooks/`, inspect its fields and parameters first so field captions match exactly.
2. Draft a clean, commented (`// ...`) paste-ready formula handling division-by-zero (`NULLIF`) and NULL edge cases.
3. Validate the formula using `lint_calc.py` (passing `--workbook <wb>` when a workbook is available).
4. Explain:
   - Recommended **Default Number Format**
   - Any **Order of Operations** considerations (e.g., whether filters need **Add to Context** for `FIXED` LODs)
   - Exact **Edit Table Calculation → Specific Dimensions** settings if it uses table calculations
5. Offer to insert or update the calculation directly in the workbook via `edit_workbook.py` (reminding the user to close the workbook in Tableau Desktop first).
