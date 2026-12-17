# Dashboard Layout, Containers & Spacing Grid

## 1. Canvas Sizing Standards

Avoid **Automatic** sizing in production: it stretches charts unpredictably on ultrawide monitors and bypasses Tableau Server/Cloud tile render caching (forcing a fresh render per viewer resolution!).

| Target Display | Recommended Fixed Size | When to Use |
|---|---|---|
| **Standard Laptop / Corporate Embed** | **1366 × 768** or **1280 × 800** | Safe single-screen fit with browser chrome & Tableau toolbar. |
| **Modern Widescreen Desktop** | **1440 × 900** or **1600 × 900** | Dense operational or analytical workspaces on 1080p+/MacBook screens. |
| **Scrollable Executive Report** | **1280 × 1400–1800** | Story-driven top-to-bottom narrative (3 distinct horizontal bands). |
| **Phone Layout** (`Device Preview`) | **375 × Auto-height** | Add explicitly (`Add Phone Layout`) whenever mobile executives view KPIs. |

---

## 2. Tiled Containers vs. Floating Objects

- **Default to Tiled Horizontal & Vertical Layout Containers (95% of zones):**
  - Align pixel-perfectly, support **Distribute Contents Evenly** (essential for KPI BAN rows!), and work seamlessly with **Dynamic Zone Visibility** (2022.3+) and collapsible sheets.
- **When Floating is appropriate (the 5%):**
  - A **Show/Hide Collapsible Filter Drawer** (`Add Show/Hide Button` on a floating Vertical container overlaid on the top-right, with opaque white background + border).
  - An **Info (`?`) Overlay Modal** explaining methodology/definitions.
  - Small transparent icon overlays when tiled nesting would add 4+ extra container wrappers.
- **Pro container-building tip in Tableau Desktop:**
  1. Drop a **Vertical** container onto the blank canvas first.
  2. Put a **Blank** object inside it temporarily as a spacer — this prevents Tableau from collapsing or hijacking drop targets while you drag sheets in, then delete the Blank!
  3. Use the **Item Hierarchy** tree in the **Layout** tab to inspect and rename every container (`Header Bar`, `KPI Row`, `Main Charts`, `Filter Drawer`).

---

## 3. Consistent Spacing & Card Tokens (8px Grid)

Use a subtle off-white canvas background (`#F3F4F6` or `#F8FAFC`) with crisp white (`#FFFFFF`) chart/KPI cards so visual groupings emerge without heavy black borders:

| Element | Outer Padding | Inner Padding | Background | Border |
|---|---|---|---|---|
| **Root Canvas Container** | `16px` all sides | `0px` | `#F3F4F6` | None |
| **Header Bar** | `0 0 12px 0` | `8px 16px` | `#FFFFFF` (or transparent) | Bottom `1px` `#E5E7EB` |
| **KPI BAN Card** | `6px` | `12px 16px` | `#FFFFFF` | `1px` `#E5E7EB` (optional top `3px` accent bar via 3px Blank!) |
| **Chart Card Container** | `6px` | `14px 16px` | `#FFFFFF` | `1px` `#E5E7EB` |

*(Result: two adjacent cards each with `6px` outer padding have a clean `12px` gutter between them, and `16 + 6 = 22px` outer margin around the canvas!)*

---

## 4. Visual Hierarchy (Z-Pattern & F-Pattern)

1. **Top-Left (Prime Real Estate):** Dashboard title, active period/filter summary subtitle (`Showing FY26 YTD · All Regions`), and primary headline KPI.
2. **Top-Right:** Global date/slice controls, Show/Hide Filter Drawer button, and "Last refreshed" timestamp.
3. **Band 1 (Top 15–20% height):** 3–5 KPI BAN cards (`Distribute Contents Evenly`).
4. **Band 2 (Middle 45% height):** Primary trend (left 60%) + primary driver breakdown (right 40%).
5. **Band 3 (Bottom 35% height):** Granular detail table / scatter / action-filtered drill-down (consider hiding until a summary mark is clicked!).
