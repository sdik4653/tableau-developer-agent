---
name: tableau-dashboard-design
description: >-
  Guides Tableau dashboard visual design, layout containers (tiled vs. floating,
  padding, fixed vs. range sizing), visual hierarchy, KPI BAN cards, color palettes
  (including custom Preferences.tps XML), typography, white space, tooltips, and
  visual accessibility, and critiques dashboard screenshots. Use when designing
  a new dashboard layout, formatting views, choosing colors/fonts, or reviewing
  screenshots in screenshots/.
---

# Tableau Dashboard Design

Turn worksheets into clean, scannable, executive-ready Tableau dashboards with clear hierarchy, disciplined color, and consistent spacing.

## References (Load on Demand)

- [layout-grid.md](./references/layout-grid.md) — Dashboard dimensions (`1366×768`, `1440×900`, scrollable long-form), Vertical/Horizontal container trees, inner/outer padding tokens, and tiled vs. floating rules.
- [kpi-templates.md](./references/kpi-templates.md) — 4 battle-tested dashboard wireframes (Executive Overview, Operational Triage, Analytical Explorer, Long-Form Story) and BAN card anatomy.
- [color-typography.md](./references/color-typography.md) — Semantic color systems, 1-accent + neutral gray rule, color-coded titles (eliminating legends), font hierarchy, and ready-to-paste `Preferences.tps` XML palettes.
- [accessibility.md](./references/accessibility.md) — WCAG AA contrast ratios (`4.5:1` text, `3:1` marks), color-blind-safe palettes (Okabe-Ito, Blue-Orange), double-encoding (`▲/▼` + color), keyboard focus order, and caption/summary text.
- [design-checklist.md](./references/design-checklist.md) — 25-point visual critique rubric used when reviewing a dashboard screenshot or `.twb` layout.

## Workflow

1. **If a screenshot is provided (or placed in `screenshots/`):**
   - View the image directly with `read_file`.
   - Score and critique it against [design-checklist.md](./references/design-checklist.md): hierarchy ("5-second test"), container alignment & breathing room, color restraint, typography scale, chart junk removal, and context/comparison benchmarks.
   - Prioritize the **top 3 visual changes** that deliver 80% of the polish before listing minor tweaks.
2. **If designing or refactoring a dashboard layout:**
   - Pick a fixed canvas size and wireframe from [layout-grid.md](./references/layout-grid.md) and [kpi-templates.md](./references/kpi-templates.md).
   - Specify the exact **Layout Container tree** (root Vertical container → Header Horizontal → KPI BAN Horizontal → Body Columns → Footer) and **Outer / Inner Padding** values (`Layout` pane in Tableau).
   - Give exact Tableau formatting menu paths (`Format → Workbook...` first for global fonts/lines so you don't override sheet by sheet!).
3. **Global formatting shortcut (Tableau 2018.2+):**
   - Always advise setting **Format → Workbook** (Fonts: All / Worksheet / Dashboard Titles; Lines: Grid Lines = Off or faint `#F1F5F9`, Zero Lines = muted, Axis Rulers = subtle) before per-sheet overrides.
