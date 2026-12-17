---
description: "Inspect a Tableau workbook (.twb/.twbx), summarize its current status and structural issues, and update reports/<workbook>/STATUS.md"
agent: "Tableau Developer"
argument-hint: "[workbook path in workbooks/, e.g. workbooks/Superstore_Sales.twbx]"
---

Inspect the target Tableau workbook (if none was specified, check `workbooks/` and list or inspect the active workbook):

1. Run `inspect_workbook.py <workbook> --write-status` from the `tableau-workbook-inspector` skill (`.github/skills/tableau-workbook-inspector/scripts/inspect_workbook.py` or `~/.copilot/skills/tableau-workbook-inspector/scripts/inspect_workbook.py`).
2. Read `reports/<workbook-stem>/STATUS.md` to check any existing goals, decisions, and open TODOs.
3. Give a clear, structured status summary:
   - Data sources (live vs. extract, joins/relationships/Custom SQL, field counts)
   - Worksheets, dashboards (including sizing), parameters, actions, and key calculations
   - Any structural or health flags (broken references, unused calcs/parameters, off-dashboard sheets)
   - 1–3 recommended next steps.
