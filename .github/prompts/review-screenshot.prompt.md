---
description: "Critique a Tableau dashboard screenshot for visual hierarchy, container layout, color/typography, accessibility, and UX interactivity"
agent: "Tableau Developer"
argument-hint: "[attach screenshot in chat or specify path in screenshots/]"
---

Review the provided dashboard screenshot (from chat attachment or `screenshots/`) using the `tableau-dashboard-design` and `tableau-usability` skills:

1. Evaluate visual hierarchy ("5-second test"), layout grid & padding, color restraint & WCAG AA contrast, chart integrity, typography, and UX/filter ergonomics against `design-checklist.md` (25-point rubric) and `ux-checklist.md` (20-point rubric).
2. If the matching `.twb`/`.twbx` is in `workbooks/`, cross-check its container structure, dashboard sizing, and actions via `inspect_workbook.py --section dashboards --section actions`.
3. Present:
   - **What's working well** (1–3 strengths)
   - **Top 3 visual & UX upgrades** (80/20 high-impact improvements with exact Tableau container, padding, hex color, and formatting steps)
   - **Secondary polish items** (tooltips, color-coded titles vs. legends, active-filter subtitle, reset/collapsible filter drawer).
