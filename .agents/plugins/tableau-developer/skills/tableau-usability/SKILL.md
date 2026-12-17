---
name: tableau-usability
description: >-
  Improves Tableau dashboard usability, interactivity, and user experience (UX):
  filter strategy, filter/highlight/URL/go-to-sheet/parameter/set actions,
  Dynamic Zone Visibility (2022.3+), collapsible filter/info drawers, drill-down
  hierarchies, Viz in Tooltip, reset-filters buttons, mobile/phone layouts, and
  UX usability heuristics. Use when the user asks how to make a dashboard easier
  to use, more interactive, intuitive, or self-service.
---

# Tableau Dashboard Usability & Interactivity

Design dashboards that guide first-time viewers effortlessly from high-level summary to specific root causes without overwhelming controls or dead-end clicks.

## References (Load on Demand)

- [interactivity-patterns.md](./references/interactivity-patterns.md) — Step-by-step Tableau recipes for Filter/Highlight/Parameter/Set Actions, Dynamic Zone Visibility (`≥ 2022.3` + sheet-swap fallback), Show/Hide Collapsible Filter Drawers, Asymmetric Drill-Downs, Reset All Filters Button, and Viz in Tooltip.
- [ux-checklist.md](./references/ux-checklist.md) — 20-point UX, onboarding, filter ergonomics, and progressive-disclosure audit rubric.

## Workflow

1. **Inspect current interactivity first:** Check `worksheets`, `dashboards`, `parameters`, and `actions` via `tableau-workbook-inspector` to see what filters, parameters, and actions already exist.
2. **Apply Progressive Disclosure (Overview → Zoom & Filter → Details on Demand):**
   - Keep only the **2–4 highest-frequency controls** always visible (e.g. Date Period, Region/Business Unit, Metric Switcher).
   - Tuck secondary filters into a **Show/Hide Collapsible Filter Container** with an **Apply** button and a **Reset Filters** button.
   - Let charts act as filters (`Filter Action` on click with clear microcopy in the subtitle: *"Click any category bar to filter the trend and order list"*).
   - Gate record-level detail tables behind a click or **Dynamic Zone Visibility** toggle so initial view stays clean and fast.
3. **Eliminate UX friction:**
   - Prevent accidental double-click zoom on maps (`Map → Map Options → uncheck Pan and Zoom` when fixed geography is intended) and accidental text-highlight blue selection persistence (dummy `TRUE`/`FALSE` self-filter deselection trick when building custom buttons).
   - Ensure every action's **Clearing the selection will** setting (`Show all values` for overview charts vs. `Exclude all values` for pop-up detail drawers) matches user expectations!
4. **Give exact Tableau UI steps:** Walk through `Dashboard → Actions → Add Action → ...` specifying **Source Sheets**, **Run action on** (`Select` vs. `Menu` vs. `Hover`), **Target Sheets**, **Clearing the selection**, and **Target Filters** (`Selected Fields`, never careless `All Fields` when unnecessary!).
