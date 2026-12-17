# Visual Accessibility in Tableau (WCAG 2.1 AA)

~8% of male viewers (and ~0.5% of female viewers) have red-green color vision deficiency, and executives often view dashboards on dim projectors or mobile screens.

## Core Checklist

1. **Never rely on red vs. green alone:**
   - Replace red/green diverging scales with **Blue / Orange** (Tableau's built-in *Orange-Blue Diverging* or *Blue-Teal*) or **Purple / Amber**.
   - If corporate policy mandates green/red for finance variance, use **dark forest green (`#15803D`)** vs. **brick crimson (`#B91C1C`)** (distinct luminance!) AND **double-encode** with directional symbols (`▲ +4.2%`, `▼ -1.8%`), `+/-` signs, or shape/position.
2. **Contrast thresholds:**
   - Body and label text (`< 18pt`): **`≥ 4.5:1`** contrast against background (e.g. `#475569` on `#FFFFFF` is `7.5:1`; avoid light gray `#9CA3AF` for readable text — `#9CA3AF` on white is only `2.5:1`!).
   - Large text (`≥ 18pt` bold BANs) and graphical chart marks/bars/lines: **`≥ 3.0:1`** against background or adjacent stacked segments (add a `1px` white border on stacked bars/treemaps/heatmaps!).
3. **Keyboard & Screen-Reader Navigation (Tableau Cloud / Server):**
   - Tableau's keyboard focus (`Tab` order) follows the **zone XML order** (top-to-bottom, left-to-right when built cleanly in tiled containers; chaotic when objects are floated out of order!).
   - Keep worksheet **Titles** and **Captions** (`Worksheet → Show Caption` or an accessible summary text zone) meaningful: screen readers announce the zone title and allow opening the **View Data** accessible HTML table (`Ctrl+Shift+Enter`).
4. **Hover-only traps:**
   - Never hide mission-critical numbers *exclusively* inside hover tooltips — touchscreens, PDFs, Slack image subscriptions, and keyboard users cannot hover cleanly. Show primary values on labels/BANs and keep secondary detail in tooltips.
5. **Readable density & target sizes:**
   - Keep interactive filter controls, buttons, and KPI click targets at least **`36×36 px`** (`44×44 px` on Phone layouts).
   - Never use font sizes `< 9pt` on desktop or `< 11pt` on mobile layouts.
