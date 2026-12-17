# Color Systems, Typography & Custom `Preferences.tps`

## 1. The Golden Rule of Dashboard Color
**Gray is your most important color.** Make 80% of marks neutral slate/gray (`#94A3B8` / `#CBD5E1`) and reserve saturated color for **one clear purpose at a time**:
- **Brand / Primary Focus:** 1 primary hue (e.g. `#2563EB` cobalt or `#0F766E` teal).
- **Semantic Alerting:** Only color exceptions (e.g., bars below target in `#D97706` amber or `#DC2626` crimson; everything meeting target stays calm blue/slate — never paint a sea of bright stoplight red & green across every mark!).
- **Categorical Limit:** Never assign > 5–6 distinct categorical colors in one chart. Group smaller categories into `"Other"` (`#CBD5E1`).

## 2. Eliminate Legends with Color-Coded Titles
Instead of making the viewer's eyes bounce between a chart and a legend box, delete the legend and color the words directly inside the sheet title/subtitle:
> **Monthly Revenue** (**2026 Actual** vs. **2025 Prior Year**)
*(Bold `#2563EB` on "2026 Actual", bold `#94A3B8` on "2025 Prior Year". Saves 100px of dashboard width and reads faster!)*

---

## 3. Typography Hierarchy (`Tableau Sans` / `Inter` / `Segoe UI`)

Stick to **one font family** across the entire workbook (`Format → Workbook → Fonts`), varying size, weight, and gray shade:

| Role | Size | Weight | Color | Notes |
|---|---|---|---|---|
| **Dashboard Title** | `18–20 pt` | Bold | `#0F172A` | Left-aligned, action/topic oriented |
| **Dashboard Subtitle / Context** | `10–11 pt` | Regular | `#64748B` | Dynamic scope + refresh date |
| **KPI BAN Value** | `24–32 pt` | Bold | `#0F172A` | Tabular numerals look cleanest |
| **Section / Chart Title** | `12–13 pt` | Semibold / Bold | `#1E293B` | State the question or takeaway |
| **Axis Labels & Mark Labels** | `9–10 pt` | Regular | `#475569` | Never rotate vertical or diagonal! |
| **Footnotes / Source Caption** | `8.5–9 pt` | Regular | `#94A3B8` | Bottom-left or info `(?)` tooltip |

---

## 4. Custom `Preferences.tps` Template

Drop into `~/Documents/My Tableau Repository/Preferences.tps` (restart Tableau Desktop to load):

```xml
<?xml version='1.0'?>
<workbook>
  <preferences>
    <!-- Color-blind-safe Okabe-Ito + Slate categorical palette -->
    <color-palette name="Exec Clean Categorical" type="regular">
      <color>#2563EB</color> <!-- Cobalt Blue -->
      <color>#EA580C</color> <!-- Burnt Orange -->
      <color>#0D9488</color> <!-- Teal -->
      <color>#7C3AED</color> <!-- Violet -->
      <color>#CA8A04</color> <!-- Ochre -->
      <color>#94A3B8</color> <!-- Muted Slate (use for 'Other' / Prior) -->
    </color-palette>

    <!-- Single-hue sequential navy ramp -->
    <color-palette name="Exec Sequential Blue" type="ordered-sequential">
      <color>#EFF6FF</color>
      <color>#BFDBFE</color>
      <color>#60A5FA</color>
      <color>#2563EB</color>
      <color>#1E3A8A</color>
    </color-palette>

    <!-- Color-blind-safe diverging Blue-Orange (avoid Red-Green!) -->
    <color-palette name="Exec Diverging Orange-Blue" type="ordered-diverging">
      <color>#C2410C</color>
      <color>#FB923C</color>
      <color>#F1F5F9</color>
      <color>#60A5FA</color>
      <color>#1D4ED8</color>
    </color-palette>
  </preferences>
</workbook>
```
