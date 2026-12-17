# Tableau Data Modeling Guide

## 1. Relationships vs. Physical Joins vs. Blending vs. Unions

| Mechanism | Layer | When to Use | Key Behavior & Pitfalls |
|---|---|---|---|
| **Relationships ("Noodles", ≥ 2020.2; Multi-Fact ≥ 2024.2)** | Logical layer | **Default choice (90% of models):** Fact-to-Dimension stars, or Multi-Fact tables at *different* grains (`Daily Sales` + `Monthly Quota`). | Preserves each table's native grain (no measure duplication!), performs **automatic join culling** (only queries tables referenced on the active sheet), and adapts inner/outer join behavior per view. Set **Performance Options** (`Many-to-One`, `Some Records Match`) if known so Tableau skips extra checks! |
| **Physical Joins** | Physical layer (double-click a logical table) | Joining 1:1 lookup columns you want materialized together into a single flat extract table, or Row-Level Security (RLS) entitlement inner joins. | Fixed join type (`Inner`/`Left`/`Right`/`Full`) executed on **every** query unless DB join culling applies. 1-to-Many joins **duplicate measures** (`SUM([Target])` inflates unless wrapped in `{FIXED [Key] : MIN([Target])}`). |
| **Unions** | Physical layer | Stacking tables/CSVs with the **same columns** (e.g. `Orders_2024.csv`, `Orders_2025.csv`, `Orders_2026.csv`). | Auto-generates `[Table Name]` / `[Sheet]` so you know each row's origin. Wildcard unions across dozens of live CSVs are slow — **always extract unions!** |
| **Data Blending** | Per-worksheet aggregate merge | Legacy fallback ONLY when combining two **Published Data Sources** on Tableau Server/Cloud (which cannot yet be related in one data source) or old Cubes. | Queries primary & secondary independently, then left-joins aggregated results in memory on linking fields (orange chain icon). Breaks `COUNTD`/`MEDIAN`/non-additive calcs across grains and scales poorly above ~50k linking members. |

---

## 2. Why Custom SQL Hurts Performance (and What to Do Instead)

When you drag **New Custom SQL** onto the canvas, Tableau wraps your SQL inside a derived subquery on *every* sheet query:
```sql
SELECT sub.region, SUM(sub.sales)
FROM (
   /* Your entire 8-table Custom SQL join runs every single time! */
) sub
GROUP BY sub.region
```
- **Consequences:** Blocks Tableau from culling unused joined tables, can defeat database optimizer statistics, and hardcodes logic invisibly inside XML.
- **Better alternatives (in order):**
  1. Create a **Database View or Materialized Table** in Snowflake/BigQuery/Postgres/SQL Server, then connect directly to the table/view.
  2. Model the raw tables directly in Tableau's **Logical Layer (Relationships)**.
  3. If Custom SQL is unavoidable and data doesn't require sub-minute freshness, **switch the connection to a `.hyper` Extract** so the Custom SQL only runs once per scheduled refresh!

---

## 3. Extract (`.hyper`) Optimization Checklist

1. **Hide Unused Fields First:** In any worksheet, click the Data source dropdown → **Hide All Unused Fields**, then re-create/refresh the Extract. `.hyper` is columnar, so dropping 60 unused wide text columns drastically cuts extract size and refresh time!
2. **Logical Tables vs. Physical Tables storage (Extract dialog):**
   - Choose **Logical Tables** (normalized) when combining multi-grain facts or 1-to-Many relationships (avoids row explosion on disk!).
   - Choose **Physical Tables** / single table when everything is already 1 flat table and you want pre-materialized calcs (`Compute Calculations Now`).
3. **Extract Filters:** Trim historical years or irrelevant tenants/regions right in the **Extract Data → Filters** dialog.
4. **Aggregate data for visible dimensions:** If the dashboard never drills below `Day × Product × Store`, check **Aggregate data for visible dimensions** (e.g. Roll up dates to `Day`) — can shrink 200M transaction rows to 2M rows!
5. **Incremental Refresh:** On append-only event/order logs, enable **Incremental Refresh** keyed on an indexed `[Updated_At]` or monotonic `[Row_ID]` (Tableau 2024.1+ also supports incremental refresh with non-unique sub-range overlap replacement!).
