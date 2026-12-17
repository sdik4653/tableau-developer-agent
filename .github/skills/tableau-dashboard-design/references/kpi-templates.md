# Dashboard Wireframes & KPI Card Templates

## 4 Proven Dashboard Archetypes

### 1. Executive Summary ("Pulse at a Glance")
- **Audience:** VP / C-suite checking weekly/monthly health in < 30 seconds.
- **Views (≤ 5 sheets):**
  ```text
  ┌──────────────────────────────────────────────────────────────────┐
  │ Title + Dynamic Filter Subtitle           [Period ▼] [Filters ☰] │
  ├───────────────┬───────────────┬───────────────┬──────────────────┤
  │  BAN 1 + ▲%   │  BAN 2 + ▼%   │  BAN 3 + ▲%   │   BAN 4 + ▲%     │
  │  + Sparkline  │  + Sparkline  │  + Sparkline  │   + Sparkline    │
  ├───────────────┴───────────────┴───┬───────────┴──────────────────┤
  │ Primary Trend vs. Prior/Target    │ Top Drivers (Bullet / Bar)   │
  │ (60% width)                       │ (40% width, click to filter) │
  └───────────────────────────────────┴──────────────────────────────┘
  ```

### 2. Operational Triage ("What Needs Action Today?")
- **Audience:** Managers, ops/support leads acting on exceptions.
- **Views:**
  - Top row: 3 exception counters (`Breached SLAs`, `At Risk (<4h)`, `Backlog vs. 7d Avg`).
  - Left 45%: Priority breakdown bar/matrix (colored only where thresholds breach!).
  - Right 55%: Actionable item queue table sorted by urgency, with **URL Action** linking directly to the CRM/ticket system (`Open Ticket ↗`).

### 3. Analytical Explorer ("Slice, Compare & Drill")
- **Audience:** Analysts & product/finance partners investigating root causes.
- **Views:**
  - Left docked sidebar (`220px` wide Vertical container): Metric switcher parameter, Date granularity parameter, 3–4 core filters, Reset Filters button.
  - Main area: Overview trend + 2 linked cross-filtering views (e.g. Region/Segment bar + Customer/Product quadrant scatter) + collapsible record-level detail drawer via **Dynamic Zone Visibility**.

### 4. Guided Analytical Story (Long-Form `1280 × 1600`)
- Band 1: Headline takeaway sentence as section header (`"Margin dipped 1.8 pts in Q3, driven by discounting in Central Furniture"`).
- Band 2: When did it happen? (Annotated timeline).
- Band 3: Where and why? (Waterfall bridge or small multiples).

---

## Anatomy of a Great KPI Card

Every KPI number needs **three pieces of context** — a lone number (`$4.2M`) cannot tell the reader whether to celebrate or worry:
1. **Clear Metric Label + Timeframe:** `NET REVENUE (YTD)`
2. **Formatted Headline Value:** `$4.24M` (3 significant digits: `$4.24M`, not `$4,238,912.47` — put exact cents in the tooltip!)
3. **Comparison Benchmark (pick 1–2):**
   - Relative delta: `▲ +8.4% vs. PYTD` (`+$328K`)
   - Goal attainment: `96.2% of $4.4M Target`
   - Micro-trend: 12-month sparkline with min/max or latest endpoint dot.
