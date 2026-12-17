# Tableau Developer Plugin (`tableau-developer`)

Interactive Tableau co-developer bundle for Antigravity.

## Included Components

- **Always-on Co-Pilot Rules (`rules/AGENTS.md`):** Enforces an interactive `Discover → Inspect → Recommend → Build → Verify → Log` workflow grounded in your actual `.twb`/`.twbx` captions, with automatic backups before any file edit.
- **Subagent (`agents/tableau-reviewer.md`):** Read-only comprehensive dashboard auditor producing a 6-category scorecard and prioritized action plan.
- **7 Skills & Stdlib Python Tooling:**
  1. `tableau-workbook-inspector` — `inspect_workbook.py` & `twb_utils.py` (workbook inventory + `STATUS.md` project memory).
  2. `tableau-chart-builder` — Chart selection matrix + 26 step-by-step Tableau chart recipes.
  3. `tableau-calculations` — `lint_calc.py` formula validator + Order of Operations, LOD, Table Calc, and Date/Format references.
  4. `tableau-dashboard-design` — Container grid layouts, KPI templates, typography, custom `Preferences.tps`, accessibility, and 25-point screenshot critique checklist.
  5. `tableau-data-performance` — `profile_data.py` (CSV/TSV/Excel/`.hyper`) & `audit_performance.py` static performance/best-practice analyzer + modeling & Performance Recorder guides.
  6. `tableau-usability` — Actions, Dynamic Zone Visibility, collapsible filter drawers, asymmetric drill-downs, reset buttons, and 20-point UX rubric.
  7. `tableau-dev-toolkit` — `edit_workbook.py` (safe backed-up edits), `diff_workbooks.py` (semantic version diffs), `data_dictionary.py` (Markdown/CSV field docs), and publishing/RLS governance guide.
