# Quillfern Home: one trusted set of sales, expense and stock numbers

Quillfern Home is a fictional home-goods brand. The data is synthetic. Nobody has signed off on these numbers, targets or actions.

## The problem

In the assumed current process, analysts export sales, ledger, budget and stock data each month and email a workbook per manager. Managers then question which numbers are right.

## What was built

One Power BI report with four pages: Executive overview, Sales and margin, Expense vs budget and Inventory health. It uses one set of KPI definitions, checked against the raw data. Each manager sees only their own channel or warehouse. The aim is that managers get their numbers without asking an analyst.

## Key findings

Whole period: January 2024 to December 2025.

- Net revenue reached $9.15M. 2025 grew 15.1% on 2024.
- Gross margin is 44.0%. Operating margin is 13.4%.
- Wholesale brings 60% of revenue but has the lowest channel margin, 39.4%.
- Living has the lowest category margin, 38.7%.
- SKU QF-S05 has the highest return rate, 15.4%.
- Expense ran 1.5% over budget. Online is 7.5% over and Marketplace 6.2%.
- Stock rose from $463,726 in January 2025 to $710,525 in December 2025. Over the whole period (Jan 2024 to Dec 2025) stock turned 4.95 times a year and covered 73.8 days of sales.

What this means:

- Wholesale is the largest channel but keeps the least margin per dollar.
- Living's prices and costs need a look.
- QF-S05 sends back the largest share of its units.
- Four cost centres are over budget. The data does not show whether the stock build-up was planned.

## Recommended actions

Owners must agree these first.

1. Review Wholesale pricing and discounts before adding more Wholesale volume.
2. Review the cost and price of Living products.
3. Find the cause of the QF-S05 returns.
4. Ask the Online and Marketplace cost centres to explain their overspend. The assumed target is within 5% of budget.
5. Check whether the stock build-up is planned. The assumed target is at least 4 turns a year.

## How trust is established

- **Checks.** One self-check script runs 87 checks. It rebuilds the totals from the raw files and compares them with the database.
- **Rejected rows.** 270 rows were excluded and counted by reason: 120 duplicates, 90 with no channel and 60 with an unknown SKU. None were guessed.
- **Access.** Row-level security limits each manager to their own rows. A user with no mapping sees no data.
- **Testing.** 14 acceptance test scenarios are recorded as passed on 2026-12-12. One defect was found and fixed that day. Two drills were not re-run.

Limits: the data is synthetic, the targets are assumptions, and no stakeholder has agreed to the owners or actions above.
