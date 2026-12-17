---
description: "Run a complete read-only 6-category audit (Performance, Data Model, Calculations, Design, Usability, Maintainability) on a Tableau workbook"
agent: "Tableau Reviewer"
argument-hint: "[workbook path in workbooks/ and optional screenshot in screenshots/]"
---

Perform a complete, read-only audit of the specified Tableau workbook (and any attached or `screenshots/` dashboard images):

1. Run `inspect_workbook.py <workbook> --format md`.
2. Run `audit_performance.py <workbook> --format md`.
3. Run `lint_calc.py --workbook <workbook> --all`.
4. If matching data files exist in `data/`, run `profile_data.py <data-file> --workbook <workbook>`.
5. If screenshots are provided, evaluate them against `design-checklist.md` and `ux-checklist.md`.
6. Save the full report to `reports/<workbook-stem>/audit-<YYYY-MM-DD>.md` and present the 6-category scorecard, Top 5 highest-leverage fixes, and 5-minute quick wins in chat.
