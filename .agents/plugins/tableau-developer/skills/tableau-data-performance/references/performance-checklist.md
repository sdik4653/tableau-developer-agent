# Tableau Performance Optimization Playbook

Target SLA: **Initial dashboard load < 3 seconds, interactive filter/click < 1.5 seconds.**

## 1. Reading Tableau's Performance Recorder
1. Open the workbook → **Help → Settings and Performance → Start Performance Recording**.
2. Open or refresh the slow dashboard (`F5`), test a slow filter, then click **Help → Settings and Performance → Stop Performance Recording**.
3. A diagnostic workbook opens automatically. Look at the **Events Sorted by Time** timeline:

| Dominant Bar Color / Event | Bottleneck Layer | Top Fixes |
|---|---|---|
| **Executing Query** (green) | Database / Extract query speed or query count | Switch to `.hyper` extract; replace Custom SQL/blends with relationships; index filter/join columns; reduce quick filters & sheets per dashboard; replace nested LODs / `COUNTD`. |
| **Compiling Query** | Complex calculation expression trees | Simplify 50-branch `IF/ELSEIF` strings into `CASE`, groups, or DB lookup tables; reduce nested LOD depth. |
| **Computing Layouts** / **Geocoding** | Too many marks, polygons, or containers | Filter/aggregate views rendering >10k marks; avoid huge scrollable crosstabs (>500 rows) on summary dashboards — hide detail tables via Dynamic Zone Visibility until filtered! |
| **Connecting to Data Source** | Auth / network latency / initial SQL | Pool connections via Published Data Source; check cloud warehouse auto-resume cold-start (Snowflake/Databricks). |
| **Blending Data** | High-cardinality secondary link | Replace Data Blending with Relationships or a joined ETL table. |

---

## 2. Quick-Win Checklist by Layer

### Filters (Silent #1 Dashboard Killer!)
- **Every visible Quick Filter Dropdown** fires a `SELECT DISTINCT` domain query on load! Keep visible quick filters to **≤ 3–5**.
- **Turn ON the `Apply` Button** on every multi-select dropdown (`Filter card menu → Customize → Show Apply Button`) so checking 5 boxes runs **1** query instead of **5**!
- **Avoid cascading `Only Relevant Values`** across 3+ filters — every click re-queries every downstream filter's domain. Prefer `All Values in Database` or `All Values in Context`.
- **High-cardinality filters (> 1,000 members, e.g. Customer / SKU):** Never render as a Multiple Values (List/Dropdown) — switch to **Custom Value List** or **Wildcard Match** so Tableau doesn't load 50,000 strings on startup!
- **Context filters:** Only promote a filter to **Context** if it meaningfully shrinks data (e.g. cuts rows by ≥ 80%, or is required for `FIXED` / `Top N` correctness); too many low-selectivity context filters add overhead.
- **Keep-Only / Exclude giant lists:** Enumerated inclusion lists of 400 IDs generate huge `IN (...)` clauses; use Sets, Top N, or rule-based conditions instead.

### Calculations
- **Boolean > Integer > String:** `DATETRUNC('year', [Order Date]) = #2026-01-01#` beats `STR(YEAR([Order Date])) = "2026"` by an order of magnitude.
- **Date literals:** Wrap literal dates in `#2026-01-01#` instead of `DATE("2026-01-01")`.
- **Push row-level string/regex calcs into Prep / SQL / Extract:** Materialize row-level calcs into `.hyper` (`Extract → Compute Calculations Now`).
- **`MIN` / `MAX` > `ATTR`:** `ATTR([X])` computes *both* `MIN([X])` and `MAX([X])`.

### Worksheets & Dashboards
- **≤ 6 worksheets per dashboard:** Consolidate 5 separate BAN worksheets into 1 multi-measure sheet when queries share the exact same grain, or keep BANs ultra-simple on a small aggregated extract.
- **Fixed Dashboard Size:** Enables Tableau Server / Cloud render caching across users!
- **Gate large detail tables:** Require the user to select a summary bar/mark before revealing the 50,000-row line-item table (`Filter Action → Clearing the selection will: Exclude all values` or **Dynamic Zone Visibility**).
