# 25-Point Tableau Dashboard Design Critique Checklist

Use this rubric when evaluating a dashboard screenshot or `.twb` layout.

## A. Hierarchy & The 5-Second Test (5 pts)
1. **Clear title & scope:** Does the top-left immediately state what the dashboard tracks, at what grain/date window, and when data was refreshed?
2. **Headline KPIs first:** Can a viewer tell in 5 seconds whether performance is good or bad (`BAN` + benchmark delta `▲/▼`)?
3. ** ≤ 6 views on one canvas:** Are views focused rather than cramming 10+ miniature charts onto one screen?
4. **Logical reading flow:** Does layout flow from *Summary (top)* → *Trends & Drivers (middle)* → *Granular Detail (bottom)*?
5. **Descriptive chart titles:** Do titles frame the insight or question (`"Profit Margin by Category vs. 15% Target"`) rather than `"Sheet 3"`?

## B. Layout, Alignment & White Space (5 pts)
6. **Fixed or bounded canvas size:** Avoids `Automatic` sizing distortion.
7. **Pixel-aligned grid:** Charts and KPI cards align cleanly along shared left/right/top edges using tiled containers (`Distribute Contents Evenly`).
8. **Breathing room:** Consistent `12–16px` gutters and inner card padding — text and bars never touch container borders.
9. **No unnecessary scrollbars inside charts:** Categorical lists either show Top N + `"Other"` or intentionally scroll only in dedicated detail tables.
10. **Clean visual grouping:** Subtle card shading (`#FFFFFF` on `#F3F4F6`) or light `1px` `#E5E7EB` borders instead of thick dark grid boxes.

## C. Color Discipline (5 pts)
11. **Same color = same meaning everywhere:** If `#2563EB` means `2026 Actual` on Chart 1, it never means `Furniture` on Chart 2!
12. **Muted baseline, bright focus:** Majority neutral gray/slate with 1 primary accent or semantic exception highlight.
13. ** ≤ 5–6 categorical hues:** No 15-color rainbow legends.
14. **Color-blind safe & double-encoded:** Avoids pure red/green without `▲/▼` or `+/-` labels; passes `4.5:1` text and `3:1` mark contrast.
15. **Legend hygiene:** Color words integrated into titles/labels wherever possible instead of detached legend boxes.

## D. Chart Integrity & Data-Ink Ratio (5 pts)
16. **Zero-baseline on bars/areas:** Bar and area axes always start at `0` (use dot/line charts if a non-zero baseline is required).
17. **Synchronized dual axes (when units match):** Same-unit dual axes are synchronized; different-unit dual axes are clearly titled.
18. **No rotated or truncated labels:** Horizontal bars used for long category names so every label reads horizontally left-to-right.
19. **Decluttered axes & gridlines:** Heavy gridlines, redundant axis titles (`"Order Date"` above `"Jan 2026, Feb 2026"`), and duplicate axis + mark labels removed (pick *either* direct mark labels *or* an axis with faint gridlines, rarely both!).
20. **Right chart for the question:** No >3-slice pies, packed bubbles, or unlabelled treemaps used for close comparisons.

## E. Typography, Numbers & Tooltips (5 pts)
21. **Single font family, ≤ 4 sizes:** Clear hierarchy across dashboard title, BANs, chart titles, and labels.
22. **Human-scaled number formatting:** BANs/axes formatted to `$4.2M` / `14.3%` (2–3 significant digits), not `$4,218,392.14`; full precision available in tooltips.
23. **Edited, conversational tooltips:** Default `Field: Value` dumps replaced with clean sentences, bold metrics, and disabled command buttons if unused.
24. **Explicit units & currency:** `$`, `%`, or units (`orders`, `days`) clear on every metric.
25. **Context & benchmarks present:** Numbers compared against prior period, target, or average reference line.
