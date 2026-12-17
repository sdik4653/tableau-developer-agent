---
name: tableau-workbook-inspector
description: >-
  Inspects Tableau workbooks (.twb and .twbx) to extract current dashboard status,
  data sources, connections, fields, calculated field formulas, parameters,
  worksheets (Rows, Columns, Marks card, filters), dashboard zones, actions, and
  structural issues, and maintains per-workbook STATUS.md project memory. Use
  whenever a user provides or references an existing Tableau workbook, asks about
  current dashboard status, or before making recommendations or edits on a workbook.
---

# Tableau Workbook Inspector

Always inspect the actual `.twb` or `.twbx` file before answering questions about an existing workbook so every field, sheet, parameter, and data source reference uses exact `[Captions]` from the file.

## Quick Commands

Run from the workspace root:

1. **Full Markdown inventory & update `reports/<workbook>/STATUS.md`:**
   ```bash
   python3 .agents/plugins/tableau-developer/skills/tableau-workbook-inspector/scripts/inspect_workbook.py workbooks/<file>.twbx --write-status
   ```
2. **Targeted section lookup** (saves context on large workbooks):
   ```bash
   python3 .agents/plugins/tableau-developer/skills/tableau-workbook-inspector/scripts/inspect_workbook.py workbooks/<file>.twb --section calcs --section worksheets
   ```
   Available `--section` values: `overview`, `datasources`, `fields`, `calcs`, `parameters`, `worksheets`, `dashboards`, `actions`, `issues`.
3. **Machine-readable JSON model:**
   ```bash
   python3 .agents/plugins/tableau-developer/skills/tableau-workbook-inspector/scripts/inspect_workbook.py workbooks/<file>.twbx --format json
   ```

Scripts:
- [inspect_workbook.py](./scripts/inspect_workbook.py) — CLI status reporter and `STATUS.md` updater.
- [twb_utils.py](./scripts/twb_utils.py) — Shared `.twb`/`.twbx` XML loader, namespace handler, backup helper, and semantic model builder.

## Workflow

1. **Locate the workbook:** Check `workbooks/` first (or the path given by the user). If multiple workbooks exist and it is ambiguous which one is active, ask briefly.
2. **Run `inspect_workbook.py --write-status`:** Generates or updates `reports/<workbook-stem>/STATUS.md` while preserving human-authored sections (`Goals & audience`, `Decisions log`, `TODO`, `Done`) above the `<!-- AUTO:START -->` marker.
3. **Read `reports/<workbook-stem>/STATUS.md`:** Review prior goals, Tableau version, target audience, decisions, and open TODOs before proposing changes.
4. **Summarize clearly for the user:**
   - **Inventory:** Data sources (live vs. extract, joins vs. relationships vs. custom SQL), worksheet count, dashboard count & sizing, key calculations, and parameters.
   - **Health / Structural flags:** Broken calculation references (`High`), empty sheets/dashboards or custom SQL (`Medium`), unused calculations/parameters (`Low`), and off-dashboard scratch sheets (`Info`).
   - **Recommended next steps:** Offer 1–3 concrete actions tailored to their goal.

## Maintaining `STATUS.md`

- Keep `Goals & audience`, `Decisions log`, `TODO`, and `Done` outside `<!-- AUTO:START --> ... <!-- AUTO:END -->` so re-running `--write-status` never overwrites project memory.
- After completing any build step or workbook edit, re-run `inspect_workbook.py --write-status` and check off completed items in `STATUS.md`.
