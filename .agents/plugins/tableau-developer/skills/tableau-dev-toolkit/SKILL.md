---
name: tableau-dev-toolkit
description: >-
  Performs safe, backed-up edits to Tableau workbooks (.twb / .twbx) via
  edit_workbook.py (adding/updating calculated fields, renaming captions/sheets,
  hiding fields, setting default number formats & field comments, resizing
  dashboards, restoring backups), computes semantic workbook diffs via
  diff_workbooks.py, generates Markdown/CSV data dictionaries via
  data_dictionary.py, and advises on Tableau Server/Cloud publishing, Row-Level
  Security (RLS), and governance. Use whenever modifying a workbook file,
  comparing workbook versions, documenting fields, or preparing for publication.
---

# Tableau Developer Toolkit

Safely edit `.twb` / `.twbx` metadata with automatic backups and XML validation, compare workbook versions semantically, generate field-level documentation, and govern published assets.

## Safety Protocol for Workbook Edits

1. **Remind the user to close the workbook in Tableau Desktop first** before running `edit_workbook.py` (otherwise saving in Tableau Desktop overwrites the file), and to reopen it afterwards.
2. **Always use `edit_workbook.py`** — never hand-edit `.twb` XML with `edit_file` unless an operation isn't supported by `edit_workbook.py` AND the user explicitly approves.
3. **What `edit_workbook.py` does automatically on every write:**
   - Lints new/updated calculation formulas against the workbook's real fields & parameters (refuses to write if `lint_calc.py` detects an `ERROR`).
   - Translates `[Field Caption]` and `[Parameter Caption]` references to Tableau's internal `[Calculation_...]` / `[Parameters].[Parameter 1]` identifiers.
   - Saves a timestamped backup to `backups/<stem>_<YYYYMMDD-HHMMSS>.<ext>`.
   - Writes atomically (repacking all non-`.twb` members unchanged for `.twbx` archives) and re-parses the saved file to verify structural integrity.
4. **Verify & Log after every edit:** Re-run `inspect_workbook.py <workbook> --write-status` (and `diff_workbooks.py <backup> <workbook>` if helpful) and log the change in `reports/<workbook>/STATUS.md`.

## CLI Reference

Run from the workspace root:

### 1. Safe Workbook Edits ([edit_workbook.py](./scripts/edit_workbook.py))
```bash
# Preview any edit without touching disk (--dry-run)
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py \
  workbooks/<wb>.twbx --dry-run add-calc --name "Profit Ratio" --formula "SUM([Profit]) / NULLIF(SUM([Sales]), 0)" --format percent1

# Add a calculated field (presets for --format: currency, currency0, percent, percent1, number, number2, thousands, millions)
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py \
  workbooks/<wb>.twbx add-calc --name "Profit Ratio" \
  --formula "// Profit as % of Sales\nSUM([Profit]) / NULLIF(SUM([Sales]), 0)" \
  --datatype real --role measure --format percent1 --comment "Net profit margin"

# Update an existing calculation's formula
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py \
  workbooks/<wb>.twbx update-calc --name "Profit Ratio" --formula "ZN(SUM([Profit]) / NULLIF(SUM([Sales]), 0))"

# Rename a field caption, set comment, set default format, or hide/unhide a field
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx rename-field --field "sls_amt" --caption "Sales Amount"
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx set-comment --field "Sales Amount" --text "Gross invoice sales in USD"
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx set-format --field "Sales Amount" --format currency0
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx hide-field --field "Legacy_Code"

# Resize a dashboard (fixed WxH) or rename a worksheet/dashboard across all references
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx set-dashboard-size --dashboard "Executive Overview" --width 1440 --height 900
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx rename-sheet --old "Sheet 1" --new "Monthly Sales Trend"

# List or restore backups
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx list-backups
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/edit_workbook.py workbooks/<wb>.twbx restore --backup backups/<file>
```
*(Operations NOT done via XML: building full worksheets/shelves or complex nested containers from scratch — give crisp Tableau UI instructions via `tableau-chart-builder` / `tableau-dashboard-design` instead!)*

### 2. Semantic Workbook Diff ([diff_workbooks.py](./scripts/diff_workbooks.py))
```bash
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/diff_workbooks.py \
  backups/<old>.twbx workbooks/<new>.twbx
```

### 3. Data Dictionary Generator ([data_dictionary.py](./scripts/data_dictionary.py))
```bash
# Writes reports/<wb>/data-dictionary.md (or --format csv)
python3 .agents/plugins/tableau-developer/skills/tableau-dev-toolkit/scripts/data_dictionary.py workbooks/<wb>.twbx
```

## References (Load on Demand)

- [publishing-governance.md](./references/publishing-governance.md) — Pre-publish QA checklist, Row-Level Security (RLS) patterns, Published Data Sources vs. embedded extracts, naming conventions, Git version-control setup for `.twb`, and Tableau Prep pointers.
