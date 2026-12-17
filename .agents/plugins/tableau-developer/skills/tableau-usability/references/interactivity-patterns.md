# Tableau Interactivity & UX Recipes

---

## 1. Cross-Filtering Action (`Click Bar to Filter Dashboard`)
Avoid the Quick-"Use as Filter"funnel icon shortcut in production — it targets *every* sheet indiscriminately using `All Fields`. Configure explicitly via **Dashboard → Actions → Add Action → Filter**:
- **Name:** `Filter by Selected Category` (descriptive — shows up if switched to Menu!)
- **Source Sheets:** Dashboard → check `[Category Bar]` only.
- **Run action on:** **Select** (check *Single-select only* if multi-select makes subtitles ambiguous).
- **Target Sheets:** Check `[Monthly Trend]` and `[Detail Table]` (leave KPI BANs unchecked if BANs should keep showing overall totals, OR check them if BANs should update — state which in the subtitle!).
- **Clearing the selection will:** **Show all values** (or **Exclude all values** for a detail sheet that should stay collapsed until clicked!).
- **Filter:** **Selected Fields** → Add Filter → `[Category]` (much faster and safer than `All Fields`).

---

## 2. Dynamic Zone Visibility (`≥ Tableau 2022.3`) — Sheet Swap & Detail Drawers
Replaces the old container-padding sheet-swap hack with one checkbox!
- **Requirement:** The controlling field/parameter must be **Boolean**, single-value, and independent of the view (a **Boolean Parameter** or a **table-scoped `{ FIXED : ... }` Boolean LOD**).
- **Example A — Toggle Chart vs. Table View:**
  1. Create Boolean Parameter `[Show Table View?]` (`False` = Chart, `True` = Table) and calc `[Show Chart View?]` = `NOT [Show Table View?]`.
  2. Place both `[Trend Chart]` and `[Trend Table]` inside the same Tiled container.
  3. Select `[Trend Table]` on the dashboard → **Layout** tab → check **Control visibility using value** → choose `[Show Table View?]`.
  4. Select `[Trend Chart]` → **Layout** tab → check **Control visibility using value** → choose `[Show Chart View?]`.
- **Example B — Pop-up Drill-Down Drawer Only When a Single Customer Is Selected:**
  1. Create Set `[Selected Customer Set]` on `[Customer ID]` (initially empty) + **Change Set Values** action (`Assign values to set` on Select; `Remove all values from set` on Clear).
  2. Create `{ FIXED : COUNTD(IF [Selected Customer Set] THEN [Customer ID] END) = 1 }` (`[Has 1 Customer Selected]`).
  3. Bind the Customer Detail Container's **Control visibility using value** to `[Has 1 Customer Selected]`!
- **Fallback (`< 2022.3`):** Put both sheets in one Vertical/Horizontal container, **Hide Title** on both, and filter each sheet on `[View Param] = "Chart"` / `"Table"` so the inactive sheet returns 0 rows and collapses.

---

## 3. Collapsible Filter Drawer (`≥ Tableau 2019.2`)
1. Add a **Floating Vertical Container** (`260px` wide) near the top-right of the dashboard.
2. Style it on the **Layout** tab: Background = `#FFFFFF`, Border = `1px solid #CBD5E1`, Outer Padding = `0`, Inner Padding = `16px`.
3. Drag all secondary filters and parameters inside this container, turn on **Show Apply Button** on multi-select filters.
4. Click the container's border dropdown (`▾`) → **Add Show/Hide Button**.
5. Drag the generated button into your tiled **Header Bar**! Right-click button → **Edit Button**:
   - Button Style: **Text Button** (or Image icon)
   - Title when hidden: `☰ Filters` · Title when item shown: `✕ Close Filters`

---

## 4. Asymmetric Hierarchy Drill-Down (Expand Just ONE Category via Set Action!)
Standard Tableau `+` hierarchy expands *every* Category into Sub-Categories at once, flooding the screen. To expand **only the clicked Category**:
1. Create a Set on `[Category]` named `[Expanded Category Set]` (empty).
2. Create `[Drill Sub-Category]`:
   ```tableau
   // Shows Sub-Categories ONLY for the clicked Category!
   IF [Expanded Category Set] THEN "  ↳ " + [Sub-Category] ELSE "" END
   ```
3. Put `[Category]` and `[Drill Sub-Category]` on **Rows**.
4. **Dashboard → Actions → Add Action → Change Set Values**:
   - Source: Sheet · Run on: **Select** · Target Set: `[Expanded Category Set]`
   - Running the action will: **Assign values to set**
   - Clearing the selection will: **Remove all values from set**

---

## 5. One-Click "Reset All Filters" Button
1. Create a tiny worksheet `Reset Filters Btn`:
   - Calc `[Reset Label]` = `"↺ Reset Filters"` on **Text**, Marks = **Text** (or Polygon/Shape), Fit = **Entire View**, light button border/shading.
2. Place `Reset Filters Btn` in your Header or Filter Drawer.
3. **Dashboard → Actions → Add Action → Filter**:
   - **Name:** `Reset All Filters`
   - **Source Sheet:** `Reset Filters Btn` (Run on: **Select**)
   - **Target Sheets:** All sheets whose quick filters you want reset
   - **Clearing the selection will:** **Show all values**
   - **Selected Fields:** Click **Add Filter** and pair each filtered field (`[Region] → [Region]`, `[Category] → [Category]`, `[Segment] → [Segment]`) — Tableau warns that fields aren't on `Reset Filters Btn`, click **OK** anyway; selecting the button pushes "All" into every listed target filter!

---

## 6. Dynamic Active-Filters Breadcrumb Subtitle
Let viewers always see what filters are active (critical for screenshots/PDF exports!):
1. On a tiny header strip sheet (sharing all global filters) or inside a title:
   - Insert `<Region>`, `<Category>`, `<Order Date>` directly in the **Worksheet Title** — Tableau automatically renders `"All"`, `"West"`, or `"West, East and 1 more"`!

---

## 7. Viz in Tooltip (Micro-Chart on Hover, Zero Canvas Clutter)
1. Build a compact target worksheet (e.g. `Tooltip Monthly Trend`, `280 × 140 px`, clean lines, no heavy titles/gridlines) and right-click its tab → **Hide** (once embedded, hidden sheets don't clutter tabs!).
2. Open the main summary worksheet → click **Tooltip** on the Marks card → **Insert → Sheets → `Tooltip Monthly Trend`**.
3. Verify the tag reads:
   ```text
   <Sheet name="Tooltip Monthly Trend" maxwidth="320" maxheight="160" filter="<All Fields>">
   ```
   *(Tip: Change `filter="<All Fields>"` to `filter="<Category>"` if you DON'T want hovering a single year bar to filter the tooltip's multi-year trend line down to 1 dot!)*

---

## 8. Multi-Dashboard Navigation Bar
Use native **Navigation** objects (Dashboard pane → drag **Navigation** into a horizontal header container):
- Set active dashboard's tab as a static highlighted Text object (`#EFF6FF` fill + bottom `3px` `#2563EB` accent) and sibling tabs as **Navigation** buttons so users always have a consistent app-like tab bar (`Overview` · `Drivers` · `Customer Detail` · `Methodology & Glossary`).
