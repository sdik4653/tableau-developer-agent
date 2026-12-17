# Publishing, Row-Level Security (RLS) & Governance Guide

---

## 1. Pre-Publish QA Checklist (Before Pushing to Tableau Cloud / Server)

1. **Data & Extracts:**
   - Hide unused fields and refresh extracts cleanly.
   - Verify database/cloud credentials are embedded or mapped via **Tableau Bridge / OAuth** on the target site.
   - Prefer **Published Data Sources** (certified in a shared `Data Sources` project) when ≥ 2 workbooks share the same model.
2. **Tabs, Sheets & Naming:**
   - Hide every helper/worksheet tab that shouldn't appear as a standalone tab (`Right-click Dashboard tab → Hide All Sheets`), then during **Server → Publish Workbook**, check **Show sheets as tabs** ONLY if multi-dashboard navigation requires tab context or URL action permissions.
   - Remove default names (`Sheet 1`, `Calculation1`, `Copy of...`) and delete or archive unused calculations & parameters.
   - Check default filter/date selections (`Latest Date Preset` checked on discrete date filters: *Filter dialog → `Filter to latest date value when workbook is opened`*).
3. **Visual & Device Check:**
   - Test in **Presentation Mode (`F7`)** and **Device Preview** (delete accidental `Auto-Generated Phone Layout` if you haven't curated it, or verify the curated Phone layout).
   - Click through every Action and click empty canvas space to verify **Clearing the selection** restores cleanly.
4. **Documentation:**
   - Generate `reports/<wb>/data-dictionary.md` (`data_dictionary.py`) and ensure key calculations have comments.

---

## 2. Row-Level Security (RLS) Best Practices

Never implement RLS with simple Quick Filters or Worksheet Filters (viewers with Web Edit or URL parameter knowledge can bypass them!). Use a **Data Source Filter** (or Tableau Cloud **Virtual Connections Data Policies**):

### Pattern: Entitlement Table Join + Data Source Filter (Scales Best)
1. Maintain a database entitlement table `User_Entitlements(username, allowed_region)`:
   - Include explicit rows for managers/admins (or an `is_admin` flag / `"ALL"` token).
2. Relate or Physical-Inner-Join `User_Entitlements` to your Fact/Dimension table on `[Region] = [Allowed_Region]` (or use a cross/entitlement clause if handling `"ALL"`).
3. Create boolean calculation `[RLS User Filter]`:
   ```tableau
   // [RLS User Filter] — Add as a DATA SOURCE FILTER = True!
   LOWER([Entitlement Username]) = LOWER(USERNAME())
   OR ISMEMBEROF("Executive_All_Access")
   ```
4. Add `[RLS User Filter] = True` under **Data Source tab → Filters (top-right Add)** (stage 2 of Order of Operations — runs before FIXED LODs and everything else!).
5. **Crucial Extract Rule for RLS:** If extracting an RLS-joined data source, choose **Logical Tables (Multiple Tables)** storage in the Extract settings! Flattening a many-to-many user entitlement join into a single physical extract table multiplies rows `Users × Facts` and explodes extract size.
6. **Test as users in Tableau Desktop:** Bottom-right status bar → **Filter as User** dropdown → switch between test users and non-entitled users to confirm zero data leakage.

---

## 3. Naming & Folder Conventions Inside the Data Pane

Switch the Data pane to **Group by Folder** (dropdown arrow next to Search → `Group by Folder`) on workbooks with > 30 fields:
- `01 · Dates & Time`
- `02 · Geography & Org`
- `03 · Customer & Product`
- `04 · Core KPIs` (official business metrics)
- `05 · YoY & Targets`
- `99 · UI Helpers` (`[Panel Row]`, `[Reset Label]`, Dynamic Zone Visibility booleans — prefix helper calcs with `_` e.g. `[_Show Drawer]` so builders immediately recognize internal plumbing!)

---

## 4. Git Version Control for Tableau Workbooks

- **Prefer `.twb` in Git + external `data/` or Published Data Sources** when collaborating via Git: `.twb` is pure UTF-8 XML (`100 KB – 5 MB`), whereas `.twbx` bundles binary `.hyper` zips.
- Enable semantic `git diff` in this repo anytime with:
  ```bash
  git config diff.tableau.textconv "python3 .agents/plugins/tableau-developer/skills/tableau-workbook-inspector/scripts/inspect_workbook.py"
  printf "*.twb diff=tableau\n*.twbx diff=tableau\n" >> .gitattributes
  ```
- Compare any two snapshots directly with `diff_workbooks.py <old> <new>`.

---

## 5. When to Move Logic Upstream to Tableau Prep / SQL / dbt

Move transformations out of Tableau Desktop calculations and into **Tableau Prep / SQL / dbt** when you need:
- Pivoting / unpivoting multi-column Excel survey or monthly-column spreadsheets (`Jan, Feb, Mar...` → `Date, Amount`).
- Multi-step deduplication, fuzzy grouping, regex splitting, or multi-hop window joins (`LAG`/`LEAD` across millions of rows).
- Scaffolding missing dates (**Date Scaffold** join so every active subscription/employee appears on every calendar day between `[Start Date]` and `[End Date]`).
