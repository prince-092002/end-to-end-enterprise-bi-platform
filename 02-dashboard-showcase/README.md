# Dashboard showcase

The report has four pages. It is built in Power BI Desktop on a star schema of synthetic data for Quillfern Home, a fictional home-goods company. The data covers January 2024 to December 2025, in USD.

Figures below are whole-period (January 2024 to December 2025) unless marked 2025. They come from the expected values file ([expected_values.md](../04-technical-implementation/powerbi/expected_values.md)) and the results in [uat-results.md](../03-validation/uat-results.md).

| Page | Primary audience |
|---|---|
| [1. Executive overview](#1-executive-overview) | Executive |
| [2. Sales and margin](#2-sales-and-margin) | Channel Manager |
| [3. Expense vs budget](#3-expense-vs-budget) | Finance Controller |
| [4. Inventory health](#4-inventory-health) | Warehouse Manager |

## What the report can do

- **Slicers.** Year and Month appear on every page. Channel, Warehouse and Category appear on Sales and margin. Warehouse and Category also appear on Inventory health. Cost centre and Account group appear on Expense vs budget.
- **Drill-downs.** On Sales and margin, a category expands to its SKUs. On Expense vs budget, an account group expands to its accounts.
- **Drill status.** The Bath to SKU drill on Sales and margin was re-checked on 2026-12-13. The Administration to Account drill on Expense vs budget was not re-checked. The Category to SKU drill on Inventory health was not tested. The Channel Manager drill and the Cost centre to Month drill were not re-run, and the Year to Quarter to Month drill was not re-run. See [uat-results.md](../03-validation/uat-results.md).
- **Insight sentence.** Each page has one sentence under its title. It states the main result for the current filter.
- **Role-based views.** Three security roles limit which rows each user sees. The Channel Manager and Warehouse Manager roles see only their own channel or warehouse. Full Access sees all rows. See [security-validation.md](../03-validation/security-validation.md).
- **Data-quality count.** The Executive overview shows how many source rows were rejected, and why.

## 1. Executive overview

![Executive overview page: net revenue, revenue vs prior year, margins, expense vs budget, monthly revenue against prior year, revenue by channel and rejected rows](screenshots/page1_executive_overview.png)

Caption: Executive overview with five headline cards (net revenue $9.15M, revenue vs prior year 15.1%, gross margin 44.0%, operating margin 13.4%, expense vs budget 1.5%), a monthly revenue line against the prior year, revenue by channel, and rejected rows by reason.

- **Business purpose.** One page that shows growth, margin, spend against budget, and whether the data can be trusted.
- **Primary audience.** Executive. The Finance Controller also uses it.
- **Business questions it answers**
  - Is revenue growing? 2025 revenue grew 15.1% on 2024.
  - Is the business making money after product cost and expense? Gross margin is 44.0% and operating margin is 13.4% over the period.
  - Which channel brings in the most revenue? Wholesale, at $5.5M, is the largest.
  - Can the numbers be trusted? 270 source rows were rejected.
- **Findings**
  1. Operating margin 14.6% in 2025, 12.0% in 2024, 13.4% over the whole period.
  2. The 270 rejected rows are 120 duplicates, 90 rows with an empty channel and 60 rows with an unknown SKU.

## 2. Sales and margin

![Sales and margin page: five sales cards, revenue and gross margin by channel, gross margin by category against the company average, and a SKU table sorted by return rate](screenshots/page2_sales_and_margin.png)

Caption: Sales and margin with net revenue $9.15M, gross units 161,455, average order value $374.91, return rate 5.6% and gross margin 44.0%. Charts show revenue and gross margin by channel, and gross margin by category against the company average. A SKU table lists return rate, highest first.

- **Business purpose.** Shows where revenue comes from, which categories and channels earn margin, and which SKUs are returned most.
- **Primary audience.** Channel Manager. The Executive also uses it.
- **Business questions it answers**
  - Which channel earns the most revenue, and at what margin?
  - Which category has the lowest gross margin?
  - Which SKUs have the highest return rate?
  - What is the average order value, and how many units are returned?
- **Findings**
  1. Wholesale brings in $5,454,802, about 60% of revenue. It also has the lowest channel gross margin, at 39.4%. Marketplace is at 51.4% and Online at 49.9%.
  2. Living has the lowest category gross margin, at 38.7%, against 44.0% for the company. Bath is highest at 51.4%.
  3. SKU QF-S05 has the highest return rate, at 15.4%, against 5.6% for all units.

## 3. Expense vs budget

![Expense vs budget page: operating expense and budget cards, variance by month, variance by cost centre and variance by account group](screenshots/page3_expense_vs_budget.png)

Caption: Expense vs budget with operating expense $2.80M, budget $2.76M and variance 1.5%. Charts show variance by month, by cost centre (positive means over budget) and by account group.

- **Business purpose.** Shows whether spend is on budget, and which cost centres and months are over.
- **Primary audience.** Finance Controller.
- **Business questions it answers**
  - Is the company over or under budget, and by how much?
  - Which cost centre is over budget, and by how much?
  - Which month had the largest variance?
  - Which account group is driving the variance?
- **Findings**
  1. Total expense is $2,798,708 against a budget of $2,757,290. That is 1.5% over budget.
  2. Online cost centre (+7.5%, $321,423 against $299,100) and Marketplace cost centre (+6.2%, $309,929 against $291,750) are over budget. West (-1.8%) and Wholesale (-3.7%) are under budget.
  3. December 2025 has the highest monthly variance, at +3.3%.

## 4. Inventory health

![Inventory health page: stock value, inventory turns, days of inventory on hand, stock value by month, by warehouse and category, and by category](screenshots/page4_inventory_health.png)

Caption: Inventory health with stock value $710,525 at the December 2025 month-end, inventory turns 4.95 and 73.8 days of inventory on hand for the whole period (2025: 4.89 and 74.6). Charts show stock value by month, by warehouse and category, and by category. A footnote says Channel Managers see company-wide stock and Warehouse Managers see their own warehouse.

- **Business purpose.** Shows how much stock is held, where it sits, and how fast it sells through.
- **Primary audience.** Warehouse Manager. The Analyst also uses it.
- **Business questions it answers**
  - How much stock is held, and is it growing?
  - Which warehouse holds the most stock value?
  - How fast does stock turn, and how many days of sales does it cover?
- **Findings**
  1. Stock value rose from $463,726 at the January 2025 month-end to $710,525 at the December 2025 month-end.
  2. At December 2025, East holds $363,169 and West holds $347,356.
  3. Inventory turns were 4.95 and days of inventory on hand 73.8 for the whole period (2025: 4.89 and 74.6).

## Limits of this showcase

- The screenshots were taken in Power BI Desktop. The Power BI Service was not tested.
- The audiences are scenario-based. No stakeholder has reviewed or approved these pages. See the [stakeholder analysis](../01-business-analysis/stakeholder-analysis.md) for the proposed sign-off roles.
- Inventory turns and days on hand are meant for Warehouse Managers and Full Access. A Channel Manager sees company-wide stock with own-channel cost of sales, so those two measures mix scopes for that role. See [security-validation.md](../03-validation/security-validation.md).
- Drill limits are listed under [What the report can do](#what-the-report-can-do) and in [uat-results.md](../03-validation/uat-results.md).
- Test users executive@ and analyst@ were not run under View as. Their expected values are listed in [expected_values.md](../04-technical-implementation/powerbi/expected_values.md).
