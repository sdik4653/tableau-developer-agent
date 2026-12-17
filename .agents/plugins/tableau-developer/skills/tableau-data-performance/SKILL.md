---
name: tableau-data-performance
description: >-
  Profiles underlying datasets (CSV, TSV, Excel, .hyper extracts) for row grain,
  cardinality, nulls, types, and unused columns, reviews Tableau data models
  (relationships vs. physical joins vs. data blending vs. Custom SQL, live vs.
  extracts), and audits workbooks for performance bottlenecks. Use whenever the
  user wants to understand their data, design a data source, speed up a slow
  dashboard, or shrink extract sizes.
---

# Tableau Data & Performance Optimization

Understand the underlying data grain first, model it cleanly in Tableau's logical layer, and eliminate query, calculation, and rendering bottlenecks systematically.

## Scripts

Run from the workspace root:

1. **Profile a dataset (`CSV` / `TSV` out of the box; `.xlsx` via `openpyxl`; `.hyper` via `tableauhyperapi`):**
   ```bash
   # CSV / TSV (stdlib only)
   python3 .agents/plugins/tableau-developer/skills/tableau-data-performance/scripts/profile_data.py data/<file>.csv --workbook workbooks/<wb>.twbx

   # Excel (.xlsx) — uses uv on demand if openpyxl isn't installed globally
   uv run --with openpyxl python3 .agents/plugins/tableau-developer/skills/tableau-data-performance/scripts/profile_data.py data/<file>.xlsx --sheet Orders

   # Tableau Extract (.hyper)
   uv run --with tableauhyperapi python3 .agents/plugins/tableau-developer/skills/tableau-data-performance/scripts/profile_data.py data/<file>.hyper
   ```
   *(Passing `--workbook` automatically cross-checks which data columns are unused by the workbook so they can be hidden before extracting!)*

2. **Static Performance & Best-Practice Audit of a `.twb` / `.twbx`:**
   ```bash
   python3 .agents/plugins/tableau-developer/skills/tableau-data-performance/scripts/audit_performance.py workbooks/<wb>.twbx
   ```

Scripts:
- [profile_data.py](./scripts/profile_data.py) — Infers column types, candidate primary keys / grain, null rates, cardinality, leading-zero traps, and unused fields.
- [audit_performance.py](./scripts/audit_performance.py) — Scores a workbook across Performance, Data model, Calculations, Design, Usability, and Maintainability.

## References (Load on Demand)

- [data-modeling.md](./references/data-modeling.md) — Relationships ("noodles", 2020.2+, multi-fact constellations in 2024.2+) vs. physical joins vs. unions vs. data blending, Custom SQL pitfalls, and star-schema grain checks.
- [performance-checklist.md](./references/performance-checklist.md) — Ordered troubleshooting playbook across Data Source / Extract, Calculations, Filters, Marks / Rendering, Dashboard Layout, and how to read Tableau's **Performance Recorder**.

## Workflow

1. **Profile & determine the grain:** Run `profile_data.py` on files in `data/` (or extract `.csv`/`.hyper` from a `.twbx` if needed). State clearly what **1 row** represents (e.g. *1 row = 1 order line item; `[Order ID]` is NOT unique!*).
2. **Audit the workbook:** Run `audit_performance.py` on the `.twb`/`.twbx`.
3. **Prioritize optimizations by leverage (biggest wins first):**
   1. **Data & Extract layer** (switching slow live/Custom SQL sources to extracts, hiding unused columns, aggregating extracts, replacing physical fan-out joins/blends with relationships, database indexes).
   2. **Filter & Dashboard query count** (cutting worksheet count ≤ 6, replacing 8+ `Only Relevant Values` quick filters with action filters/parameters + `Apply` buttons).
   3. **Calculation pushdown** (moving string/date parsing to ETL/extract time, replacing nested LODs/`COUNTD` where simpler math works, boolean flags over string `IF`s).
   4. **Rendering / mark count** (aggregating or filtering >10k-mark scatter/table dumps, fixed dashboard sizing for Server tile cache reuse).
4. **Verify runtime with Performance Recorder:** Tell the user how to capture real timings (`Help → Settings and Performance → Start Performance Recording`, interact, then `Stop Performance Recording`) and offer to inspect the resulting recording workbook if they save it to `workbooks/`.
