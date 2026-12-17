# Level of Detail (LOD) Patterns

Syntax: `{ (FIXED | INCLUDE | EXCLUDE) [Dim 1], [Dim 2] : AGG([Measure]) }`

| Keyword | Grain Compared to View | Filter Sensitivity | Best For |
|---|---|---|---|
| **`FIXED`** | Exact dimensions listed (independent of view) | Ignores blue Dimension Filters; obeys **Context** (gray) & Data Source filters | Cohorts, row-level customer attributes, deduping joins, stable denominators |
| **`INCLUDE`** | View dimensions **+** listed dimensions | Obeys standard Dimension Filters | "Average of customer totals per Region" without putting `[Customer]` on the view |
| **`EXCLUDE`** | View dimensions **−** listed dimensions | Obeys standard Dimension Filters | Comparing a sub-category against its parent category total on the same row |

---

## 12 Essential LOD Recipes

### 1. Customer Acquisition Date (Cohort Year / Month)
```tableau
// [Customer First Order Date] (Dimension!)
{ FIXED [Customer ID] : MIN([Order Date]) }
```
Because `FIXED` returns a row-level-usable result, `[Customer First Order Date]` can be dragged directly to **Columns/Rows/Color as a Dimension** to build cohort retention tables!

### 2. New vs. Returning Customer Flag
```tableau
// [Customer Type]
IF DATETRUNC('year', [Order Date]) = DATETRUNC('year', { FIXED [Customer ID] : MIN([Order Date]) })
THEN "New"
ELSE "Returning"
END
```

### 3. Customer Order Frequency Bins (Purchase Count Distribution)
```tableau
// [Orders per Customer] — Convert to Dimension or Create Bins on it!
{ FIXED [Customer ID] : COUNTD([Order ID]) }
```
Put `[Orders per Customer]` (Discrete Dimension) on **Columns** and `COUNTD([Customer ID])` on **Rows** to see how many customers bought 1x, 2x, 3x+.

### 4. Second Purchase Date & Time-to-Second-Order
```tableau
// [Second Order Date]
{ FIXED [Customer ID] :
    MIN(IF [Order Date] > { FIXED [Customer ID] : MIN([Order Date]) } THEN [Order Date] END)
}

// [Days to 2nd Order]
DATEDIFF('day', { FIXED [Customer ID] : MIN([Order Date]) }, [Second Order Date])
```

### 5. Order Basket Size (Average Order Value Across Categories)
When rows are order *lines*, `AVG([Sales])` gives average *line* item value, NOT average *order* value!
```tableau
// [Avg Order Value (INCLUDE)] — Respects view dimensions & filters automatically
AVG({ INCLUDE [Order ID] : SUM([Sales]) })
```
(Or without an LOD when no order spans multiple view partitions: `SUM([Sales]) / COUNTD([Order ID])` — faster!)

### 6. Deduplicating a 1-to-Many Join Fan-Out
If joining `Orders` to `Order_Returns` duplicated `[OrderTarget]` across 4 line items:
```tableau
// [Deduped Order Target] — Collapse to 1 value per Order ID before summing
SUM({ FIXED [Order ID] : MIN([OrderTarget]) })
```
*(Even better in Tableau 2020.2+: use **Relationships** instead of physical joins so Tableau preserves each table's native grain automatically!)*

### 7. Percent of Total Immune to Dimension Filters
```tableau
// [% of All-Company Sales]
SUM([Sales]) / SUM({ FIXED : SUM([Sales]) })
```
Add `[Order Date]` to **Context** if date filters *should* update the denominator while `[Category]` filters do not.

### 8. Sub-Category vs. Parent Category Benchmark (`EXCLUDE`)
On a sheet showing `[Category]` and `[Sub-Category]` on Rows:
```tableau
// [Category Total Sales] — Strips [Sub-Category] while keeping [Category] & active filters
ATTR({ EXCLUDE [Sub-Category] : SUM([Sales]) })

// [Share of Parent Category]
SUM([Sales]) / SUM({ EXCLUDE [Sub-Category] : SUM([Sales]) })
```

### 9. Dataset Max Date Anchor
```tableau
// [Latest Data Date]
{ FIXED : MAX([Order Date]) }
```

### 10. Customer Has Bought Product X (Cross-Sell Cohort Filter)
"Show *all* purchases made by customers who have ever bought `Tables`":
```tableau
// [Bought Tables Ever?]
{ FIXED [Customer ID] : MAX([Sub-Category] = "Tables") }
```
Filter `[Bought Tables Ever?] = True`, then plot `[Sub-Category]` by `SUM([Sales])` to see what else they buy!

### 11. Latest Status / Snapshot Value per Entity
When an entity (`[Account ID]`) has multiple historical snapshot rows and you want only its latest row's `[MRR]`:
```tableau
// [Is Latest Snapshot]
[Snapshot Date] = { FIXED [Account ID] : MAX([Snapshot Date]) }

// [Current MRR]
SUM(IF [Is Latest Snapshot] THEN [MRR] END)
```

### 12. Proportion of Profitable Customers per Region (`INCLUDE`)
Without `[Customer ID]` on the sheet, count or average a customer-level condition inside each `[Region]`:
```tableau
// [% Profitable Customers]
SUM({ INCLUDE [Customer ID] : IIF(SUM([Profit]) > 0, 1, 0) })
/
COUNTD([Customer ID])
```
