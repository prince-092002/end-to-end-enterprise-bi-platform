# KPI dictionary

This dictionary defines the 12 headline KPIs for the Quillfern Home case study. No owner has agreed to a definition or a target. Owners are proposed. Every target marked "Assumed" is a placeholder, not a finding. The targets should be revisited once the figures have been reviewed with stakeholders.

Money is in USD, with no tax and no shipping. Data is monthly, from January 2024 to December 2025. No reporting frequency is set for each KPI separately. Each KPI is shown for whatever month range the Year and Month slicers select.

Owner means the role that answers for the number when it is questioned.

## Headline KPIs

### 1. Net revenue

| Field | Detail |
|---|---|
| Business definition | Money from sales after discounts and returns. |
| Calculation | Sum of quantity × unit price × (1 − discount) over sales lines. Returns are negative lines. |
| Unit | USD |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Executive |
| Target | Assumed: 5% growth on the same months last year |
| How to read it | Total sales value after discounts and returns. Returns reduce it. |

### 2. Gross Units Sold

| Field | Detail |
|---|---|
| Business definition | Units sold, before returns. |
| Calculation | Sum of positive quantities. |
| Unit | Units |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Channel Manager |
| Target | Assumed: 5% growth on the same months last year |
| How to read it | Units shipped out before any units are sent back. Return rate uses it as the base. |

### 3. Average order value

| Field | Detail |
|---|---|
| Business definition | Average net revenue per order. |
| Calculation | Net revenue ÷ distinct orders that have at least one positive line. |
| Unit | USD per order |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Channel Manager |
| Target | Assumed: no fall against the same months last year |
| How to read it | Typical value of one order. Orders that only contain returns are not counted. |

### 4. Return rate

| Field | Detail |
|---|---|
| Business definition | Share of units sent back, by return date. |
| Calculation | Returned units ÷ Gross Units Sold. Returned units are the absolute sum of negative quantities. |
| Unit | % of units |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Channel Manager |
| Target | Assumed: 8% or lower |
| How to read it | Lower is better against the target. A return is counted in the month it is returned, not the month it was sold. |

### 5. Gross margin %

| Field | Detail |
|---|---|
| Business definition | Share of net revenue left after product cost. |
| Calculation | (Net revenue − COGS) ÷ net revenue. COGS = quantity × standard unit cost. |
| Unit | % of net revenue |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Executive |
| Target | Assumed: 45% or higher |
| How to read it | Margin after product cost only. It does not include operating expense. |

### 6. Revenue YoY %

| Field | Detail |
|---|---|
| Business definition | Change in net revenue against the same months last year. |
| Calculation | (Net revenue − prior-year net revenue) ÷ prior-year net revenue. Blank for 2024. |
| Unit | % change |
| Frequency | Monthly data; compares each month with the same month a year earlier |
| Proposed owner | Executive |
| Target | Assumed: 5% or higher |
| How to read it | Growth against the same months of the prior year. Blank for 2024 because there is no prior year in the data. |

### 7. Operating expense

| Field | Detail |
|---|---|
| Business definition | Total of general-ledger expense lines. |
| Calculation | Sum of expense amounts. |
| Unit | USD |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Finance Controller |
| Target | Equal to budget (see Expense variance %) |
| How to read it | Total operating expense. It covers general-ledger expense lines only. |

### 8. Expense variance %

| Field | Detail |
|---|---|
| Business definition | How far actual expense is over or under budget. |
| Calculation | (Actual expense − budget expense) ÷ budget expense. Positive means over budget. |
| Unit | % of budget |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Finance Controller |
| Target | Assumed: within ±5% of budget |
| How to read it | Positive means spending is over budget. Negative means under budget. The budget covers operating expense only (assumption A-03). |

### 9. Operating margin %

| Field | Detail |
|---|---|
| Business definition | Share of net revenue left after product cost and operating expense. |
| Calculation | (Net revenue − COGS − operating expense) ÷ net revenue. |
| Unit | % of net revenue |
| Frequency | Monthly data; shown for the selected month range |
| Proposed owner | Executive |
| Target | Assumed: 15% or higher |
| How to read it | Margin after both product cost and operating expense. It is usually lower than gross margin, because it also deducts operating expense. |

### 10. Inventory value

| Field | Detail |
|---|---|
| Business definition | Value of stock on hand at the end of the last month in the filter. |
| Calculation | Month-end units on hand × unit cost, at the last month in the filter. |
| Unit | USD |
| Frequency | Month-end; the value shown is for the last month in the selected range |
| Proposed owner | Warehouse Manager |
| Target | Assumed: no rise for 3 months in a row |
| How to read it | Stock value at a point in time, not a total over the period. Stock is shared across channels and kept per warehouse (assumption A-04). |

### 11. Inventory turns (annualised)

| Field | Detail |
|---|---|
| Business definition | How many times stock is sold through in a year. |
| Calculation | COGS ÷ Average Inventory × 12 ÷ Months in Filter. |
| Unit | Times per year |
| Frequency | Shown for the selected month range, annualised |
| Proposed owner | Warehouse Manager |
| Target | Assumed: 4 or more a year |
| How to read it | Higher means stock sells through faster. For a Channel Manager, the report mixes own-channel COGS with company-wide stock, so the figure is not meant for that role (see the dashboard requirements). |

### 12. Days of inventory on hand

| Field | Detail |
|---|---|
| Business definition | How many days of sales the stock covers. |
| Calculation | Average Inventory ÷ (COGS ÷ Days in Filter). |
| Unit | Days |
| Frequency | Shown for the selected month range |
| Proposed owner | Warehouse Manager |
| Target | Assumed: 90 days or fewer (consistent with turns of 4 or more) |
| How to read it | Lower means less stock per day of sales. The same Channel Manager limit as turns applies. |

## Supporting measures

These measures are used inside the formulas above. They are not headline KPIs.

| Measure | Meaning |
|---|---|
| COGS | Quantity × standard unit cost, summed over sales lines. Unit cost is assumed constant for 24 months (assumption A-02). |
| Returned units | Absolute sum of negative quantities. |
| Orders | Distinct order IDs with at least one positive line. |
| Average Inventory | For each month-end in the filter, sum inventory value. Then average those monthly totals across the months in the filter. |
| Months in Filter | Count of distinct year-month values in the date table that stay in the filter. |
| Days in Filter | Count of date rows that stay in the filter. |
| Prior-year net revenue | Net revenue for the same months one year earlier. |
| Rejected rows | Count of rows removed in cleaning, with the reason for each. |

## Rules

1. Money is in USD. No tax, no shipping.
2. Net revenue uses the sales-line formula above. A return is a negative-quantity line, counted on its return date.
3. Gross Units Sold ignore returns. Return rate uses the return date.
4. COGS uses the product's standard unit cost. The unit cost is assumed constant for 24 months (A-02).
5. Average order value counts only orders that have at least one positive line.
6. Revenue YoY % compares the same months of the prior year. It is blank for 2024.
7. Operating expense is the sum of general-ledger expense lines only.
8. The budget is for expense only, at month, account and cost centre. There is no revenue budget. Revenue targets are in the target column above.
9. Operating margin subtracts both COGS and operating expense from net revenue.
10. Inventory value is the month-end value at the last month in the filter.
11. Inventory is per warehouse. It is shared across channels (A-04).
12. Cost centres are Online, Wholesale and Marketplace (one per channel), East and West (one per warehouse), and Corporate.
13. Every sales line has exactly one channel and one warehouse.
14. Rejected rows are excluded from every KPI. Each one is counted with its reason.
15. Where a formula divides by zero, the KPI shows blank. This is an assumption and is not yet tested.
16. Completeness checks: channel revenue summed across channels equals total revenue. Warehouse revenue and inventory, summed across warehouses, each equal the totals. Channel, warehouse and Corporate expense, summed, equal total expense.

## Display-only measures

The report uses additional display-only measures for reference labels, insight sentences and colour rules. They change no KPI. Each KPI above keeps its own formula. The list and the technical detail are in [solution-architecture.md](../04-technical-implementation/solution-architecture.md).
