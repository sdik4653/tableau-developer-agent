# 20-Point Tableau UX & Usability Audit Checklist

## A. Onboarding & Orientation (5 pts)
1. **Self-explanatory header:** Title + 1-line subtitle explain *who* this is for and *how* to interact (*"Click a Region to filter; hover bars for 12-month trend"*).
2. **Active filter visibility:** Current date range and active filter selections are visible in the header/subtitle (safe for screenshots!).
3. **Data freshness & source badge:** `"Data through <Max Date> · Source: Orders Extract"` visible in header or footer.
4. **Glossary / `(?)` info overlay:** Business metric definitions (e.g. how `Net Margin %` or `Active Customer` is calculated) accessible via a Show/Hide `(?)` button without leaving the dashboard.
5. **App-like navigation:** Multi-dashboard workbooks provide clear top/left **Navigation** buttons and hide raw helper worksheet tabs on publish.

## B. Filter & Control Ergonomics (5 pts)
6. ** ≤ 4 primary controls visible:** Secondary filters live in a collapsible `☰ Filters` drawer.
7. **Right control widget per cardinality:**
   - 2–4 choices → Single/Multi-value Radio or Parameter pill
   - 5–50 choices → Dropdown (`Single Value (dropdown)` or `Multiple Values (dropdown)` with **Apply** button!)
   - > 500 choices → `Wildcard Match` or `Custom Value List` (never a giant scrolling checklist!)
8. **Logical filter ordering & defaults:** Controls ordered left-to-right / top-to-bottom from broadest (`Date`, `Region`) to narrowest (`Sub-Category`), defaulting to a fast, meaningful current view (`YTD` rather than 10 years of raw history).
9. **Easy recovery ("Reset Filters"):** Users can return to the default unfiltered state in 1 click without hunting which bar or dropdown they clicked 2 minutes ago.
10. **No dead / zero-row traps without explanation:** Empty filter combinations display a helpful message (e.g. floating `"No matching records for selected filters — click Reset"` behind a tiled white-background worksheet!).

## C. Interactive Actions & Flow (5 pts)
11. **Predictable action triggers:** `Select` (click) filters or drills; `Hover` only highlights or shows tooltips (never trigger slow cross-dashboard filter queries or URL jumps on accidental mouse `Hover`!).
12. **Clean action deselection:** Clearing a click selection restores the expected view (`Show all values` on summary views; `Exclude all values` on pop-up detail drawers).
13. **Scoped action fields:** Actions specify `Selected Fields` explicitly so unintended dimensions don't over-filter target charts.
14. **Actionable outbound links (`URL Actions`):** Detail tables include direct deep links (`Open Order #1042 in CRM ↗`) via `Menu` or a dedicated link icon column.
15. **Smart Viz in Tooltip:** Tooltips filter by the intended entity dimension (without accidentally filtering out the time axis inside a tooltip trend!).

## D. Device, Export & Accessibility Readiness (5 pts)
16. **Phone / Tablet layout reviewed:** Either auto-generated mobile layouts are deleted (so mobile gets full desktop view cleanly) or a dedicated **Phone** layout is curated top-to-bottom with `≥ 44px` tap targets.
17. **PDF / Image subscription legibility:** Headline insights don't depend solely on hovering or scrolling inside a 4-row mini-window.
18. **Clean View Data / Crosstab export:** Hidden helper calcs (`Calculation_9182...`, `[Panel Row]`) are hidden or cleanly named so `Download → Crosstab` isn't polluted.
19. **Logical keyboard `Tab` order:** Tiled container hierarchy matches visual top-to-bottom reading order.
20. **Color-blind & contrast compliant:** Double-encoded `▲/▼` variances and WCAG AA contrast (`≥ 4.5:1` text, `≥ 3:1` marks).
