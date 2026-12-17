---
description: "Recommend the best Tableau chart for an analytical question and provide exact click-by-click build instructions"
agent: "Tableau Developer"
argument-hint: "[analytical question or chart type, e.g. 'YoY KPI BAN cards' or 'compare actual vs budget across 15 products']"
---

Help design and build a Tableau chart for the user's request using the `tableau-chart-builder` skill:

1. If a workbook exists in `workbooks/`, inspect its fields first so every shelf instruction uses real `[Field Captions]`.
2. Recommend 1–3 chart options with brief trade-offs (citing `chart-chooser.md`) and highlight the best fit.
3. Provide numbered, click-by-click Tableau build steps (citing `chart-recipes.md` where applicable):
   - Columns, Rows, and Filters shelves (explicitly stating Discrete blue vs. Continuous green pills)
   - Marks card type and Color / Size / Label / Detail / Path / Tooltip encodings
   - Dual-Axis synchronization, Reference Lines, or Table Calculation `Compute Using` settings
   - Any helper calculated fields (validated via `lint_calc.py`) and clean-up formatting steps.
