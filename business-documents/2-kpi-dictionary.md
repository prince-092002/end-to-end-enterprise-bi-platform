# KPI dictionary

Status: Plan and Build complete; UAT run 2026-12-12; no stakeholder sign-off (fictional case). No owner has agreed to a definition or a target.

Every target marked "Assumed" is a placeholder. It is not a finding. Revisit each target after the first Build run.

## KPIs

| KPI | Definition | Formula | Source table | Owner | Target |
|---|---|---|---|---|---|
| Net revenue | Money from sales after discounts and returns | Sum of quantity × unit price × (1 − discount) over sales lines. Returns are negative lines. | fact_sales (from sales_order_lines) | Executive | Assumed: 5% growth on the same months last year |
| Gross Units Sold | Units sold, before returns | Sum of positive quantities | fact_sales | Channel Manager | Assumed: 5% growth on the same months last year |
| Average order value | Average net revenue per order | Net revenue ÷ distinct orders that have at least one positive line | fact_sales | Channel Manager | Assumed: no fall against the same months last year |
| Return rate | Share of units sent back, by return date | Returned units ÷ Gross Units Sold. Returned units = absolute sum of negative quantities. | fact_sales | Channel Manager | Assumed: 8% or lower |
| Gross margin % | Share of net revenue left after product cost | (Net revenue − COGS) ÷ net revenue. COGS = quantity × standard unit cost. | fact_sales, dim_product | Executive | Assumed: 45% or higher |
| Revenue YoY % | Change in net revenue against the same months last year | (Net revenue − prior-year net revenue) ÷ prior-year net revenue. Blank for 2024. | fact_sales | Executive | Assumed: 5% or higher |
| Operating expense | Total of general-ledger expense lines | Sum of expense amounts | fact_expense (from gl_expenses) | Finance Controller | Equal to budget (see the variance KPI) |
| Expense variance % | How far actual expense is over or under budget | (Actual expense − budget expense) ÷ budget expense. Positive means over budget. | fact_expense, fact_budget | Finance Controller | Assumed: within ±5% of budget |
| Operating margin % | Share of net revenue left after product cost and operating expense | (Net revenue − COGS − operating expense) ÷ net revenue | fact_sales, fact_expense | Executive | Assumed: 15% or higher |
| Inventory value | Value of stock on hand at the end of the last month in the filter | Month-end units on hand × unit cost, at the last month in the filter | fact_inventory, dim_product | Warehouse Manager | Assumed: no rise for 3 months in a row |
| Inventory turns (annualised) | How many times stock is sold through in a year | COGS ÷ Average Inventory × 12 ÷ Months in Filter | fact_sales, fact_inventory | Warehouse Manager | Assumed: 4 or more a year |
| Days of inventory on hand | How many days of sales the stock covers | Average Inventory ÷ (COGS ÷ Days in Filter) | fact_sales, fact_inventory, dim_date | Warehouse Manager | Assumed: ≤ 90 days (assumed; consistent with turns ≥ 4) |

Owner means the role that answers for the number when it is questioned. It is proposed, not agreed.

## Supporting measures

These are used inside the formulas above. They are not headline KPIs. Their DAX names are in the model spec.

| Measure | Meaning |
|---|---|
| COGS | Quantity × standard unit cost, summed over sales lines |
| Gross Units Sold | Sum of positive quantities |
| Returned units | Absolute sum of negative quantities |
| Orders | Distinct order IDs with at least one positive line |
| Average Inventory | For each month-end in the filter, sum inventory_value. Then average those monthly totals across the months in the filter. |
| Months in Filter | Count of distinct year-month values in dim_date that stay in the filter |
| Days in Filter | Count of dim_date rows that stay in the filter |
| Budget expense | Sum of budget amounts |
| Prior-year net revenue | Net revenue for the same months one year earlier |
| Rejected rows | Count of rows in `rejected_rows`, with reason |

## Display-only measures

These 25 measures only feed the dashboard: the "2025: x" reference labels, the insight sentences, the whole-period year-on-year tile (Revenue YoY Display), and the colour rules. They are in the `Folder: Display` group of `powerbi/measures.dax`. They change no KPI. Each KPI above keeps its own formula, and no KPI uses these measures.

Latest Year, Revenue YoY Display, Net Revenue Latest, Gross Units Latest, Average Order Value Latest, Return Rate Latest, Gross Margin Latest, Operating Margin Latest, Operating Expense Latest, Budget Expense Latest, Expense Variance Latest, Inventory Turns Latest, Days of Inventory Latest, Expense vs Budget Text, Budget Status Word, Insight Overview, Insight Sales, Insight Expense, Insight Inventory, Variance Colour, Return Rate Colour, Gross Margin Colour, Gross Margin All Products, Category Colour, Gross Margin Bar Colour.

## Rules

1. Money is in USD. No tax, no shipping.
2. Net revenue uses the sales-line formula above. A return is a negative-quantity line, counted on its return date.
3. Gross Units Sold ignore returns. Return rate uses the return date.
4. COGS uses the product's standard unit cost from the products table. The unit cost is assumed constant for 24 months (assumption A-02).
5. Average order value counts only orders that have at least one positive line.
6. Revenue YoY % compares the same months of the prior year. It is blank for 2024, because there is no prior year. For 2025 it compares Jan to Dec 2025 with Jan to Dec 2024.
7. Operating expense is the sum of general-ledger expense lines only.
8. The budget is for expense only, at month, account and cost centre. There is no revenue budget. Revenue targets are in the target column above.
9. Operating margin subtracts both COGS and operating expense from net revenue.
10. Inventory value is the month-end value at the last month in the filter. Average Inventory is defined in the supporting measures above.
11. Inventory turns and days on hand use the formulas above. Both use COGS from the sales lines, Average Inventory, and Months in Filter or Days in Filter, as defined in the supporting measures.
12. Inventory is per warehouse. It is shared across channels (assumption A-04).
13. Cost centres are: Online, Wholesale, Marketplace (one per channel), East, West (one per warehouse), and Corporate.
14. Every sales line has exactly one channel and one warehouse.
15. Rejected rows are excluded from every KPI. Each one is counted with its reason in the data-quality table.
16. Where a formula divides by zero, the KPI shows blank (assumption; not yet tested).
17. Completeness rules, used in testing:
    - Channel Manager revenue, summed across channels, equals total revenue.
    - Warehouse Manager revenue and inventory, summed across warehouses, each equal the totals.
    - Channel, warehouse and Corporate expense, summed, equal total expense.

Next: [3. Model spec](3-model-spec.md). Previous: [1. Business spec](1-business-spec.md).
