---
applyTo: "**/*.{twb,tps}"
---

# Tableau XML (`*.twb`, `Preferences.tps`) Safety Rules

- **Do NOT hand-edit `.twb` XML directly in the editor** unless the user explicitly approves a manual XML edit. Instead, run `edit_workbook.py` from the `tableau-dev-toolkit` skill (`.github/skills/tableau-dev-toolkit/scripts/edit_workbook.py` or `~/.copilot/skills/tableau-dev-toolkit/scripts/edit_workbook.py`), which automatically lints formulas, maps captions to internal `[Calculation_...]` / `[Parameters].[...]` IDs, backs up the file to `backups/`, and validates the saved XML.
- Always remind the user to close the `.twb` / `.twbx` in Tableau Desktop before running `edit_workbook.py`.
- Never expose database usernames, passwords, OAuth tokens, or server URLs from `<connection>` elements in responses.
- For `Preferences.tps` custom color palettes:
  - Wrap palettes inside `<workbook><preferences>...</preferences></workbook>`.
  - Valid `<color-palette>` `type` attributes are strictly: `regular` (categorical), `ordered-sequential`, and `ordered-diverging`.
  - Use 6-digit uppercase/lowercase hex codes (`<color>#2563EB</color>`). Remind the user to place `Preferences.tps` in `My Tableau Repository` and restart Tableau Desktop.
