# Dashboard requirements

The report has four visible pages and one hidden RLS check page. The hidden page is used only for testing. Row-level security (RLS) limits the rows each user sees. It does not hide pages. The full RLS rules are in [solution-architecture.md](../04-technical-implementation/solution-architecture.md).

Screenshots of each page are in [02-dashboard-showcase/screenshots](../02-dashboard-showcase/screenshots/). Headline values for each page are in [expected_values.md](../04-technical-implementation/powerbi/expected_values.md). KPI formulas are in [kpi-dictionary.md](kpi-dictionary.md).

Each acceptance criterion is mapped to the pages it covers in section 5.

## Page 1: Executive overview

| Item | Detail |
|---|---|
| Purpose | One view of growth, margin, cost against budget and data completeness. |
| Audience | Executive, Finance Controller (Full Access). |
| Business questions | Is revenue growing against last year? Is margin holding? Are costs on budget? Is the data complete? |
| Required KPIs | Net revenue, Revenue YoY %, Gross margin %, Operating margin %, Expense variance %, Rejected rows. |
| Filters | Year, Month. |
| Drill-downs | The revenue trend uses the month field. The Year > Quarter > Month drill was not re-run after the final visual changes. |
| Acceptance criteria | AC-03 (measures match the hand calculation, UAT-01 to UAT-04), AC-06 (UAT-09 and UAT-10), AC-07 (totals reconcile), AC-02 (kept plus rejected rows equal raw rows). |
| Known limitations | The Revenue vs prior year tile has no reference label. The data-quality panel is blank for Channel and Warehouse Managers (R-11). |

Current visuals:

- **KPI row.** Net revenue (the focal tile), Revenue vs prior year, Gross margin %, Operating margin % and Expense vs budget. Each tile has a 2025 reference label, except Revenue vs prior year. The expense tile shows the expense text, for example "$2.80M vs $2.76M budget".
- **Line chart.** Net revenue by month against the prior year. The prior year is a dashed grey line, and the net revenue area is shaded.
- **Bar chart.** Net revenue by channel, with data labels.
- **Data-quality panel.** A Rejected Rows card and a table of the count by reason (duplicate, empty channel, unknown SKU). Rejected rows are not shown individually (R-11).

## Page 2: Sales and margin

| Item | Detail |
|---|---|
| Purpose | Show which channel, category and SKU drive revenue, and where margin and returns sit. |
| Audience | Channel Manager (own channel), Warehouse Manager (own warehouse), Executive. |
| Business questions | Which channel, category and SKU drive revenue? Which category has the lowest gross margin %? Which SKUs have the highest return rate? What is the average order value? |
| Required KPIs | Net revenue, Gross Units Sold, Average order value, Return rate, Gross margin %. |
| Filters | Year, Month, Channel, Warehouse, Category. No visual on this page shows inventory, so every slicer on this page reaches only sales and margin visuals. |
| Drill-downs | Category > SKU. Re-checked on 2026-12-13: Bath expands to its 15 SKUs, and QF-B01 shows 51.5%, which matches the SKU table. |
| Acceptance criteria | AC-08 (the questions on lowest category margin and highest SKU return rate), AC-03, AC-06 (channel and warehouse scope, UAT-05 to UAT-10). |
| Known limitations | None recorded for this page beyond the report-wide limits in section 6. |

Current visuals:

- **KPI row.** Net revenue (the focal tile), Gross units sold, Average order value, Return rate and Gross margin, each with a 2025 reference label.
- **Bar chart.** Net revenue by channel.
- **Bar chart.** Gross margin % by channel.
- **Clustered column chart.** Gross margin % by category, sorted from highest to lowest. Each category is a column. A grey dashed line shows the all-product gross margin. Columns are amber when a category is below the all-product margin, and violet otherwise. In the current data, Living is the only category below the line.
- **SKU table.** SKU performance, sorted by return rate with the highest first. The table has data bars. Return rates of 11% or more are shown in red.

## Page 3: Expense vs budget

| Item | Detail |
|---|---|
| Purpose | Show which cost centre and account group are over or under budget, and by how much. |
| Audience | Finance Controller (all cost centres). Channel Manager and Warehouse Manager (own cost centre only). |
| Business questions | Which cost centre is over budget, and by how much? Which account group drives the gap? |
| Required KPIs | Operating expense, Budget expense, Expense variance %. |
| Filters | Year, Month, Cost centre, Account group. The Cost centre slicer changes only the expense and budget visuals on this page. |
| Drill-downs | Account group > Account. Administration > Account was not re-checked on the bar chart. Cost centre > Month was not re-run after the final visual changes. |
| Acceptance criteria | AC-08 (the Finance Controller question on cost centres over budget), AC-07 (channel, warehouse and Corporate expense sum to total expense), AC-06 (own cost centre only for the manager roles). |
| Known limitations | The Administration to Account drill has not been re-checked on the bar chart. The cost centre to month drill was not re-run after the final visual changes. |

Current visuals:

- **KPI row.** Variance to budget (1.5% over) (the focal tile), Operating expense and Budget expense, each with a 2025 reference label.
- **Column chart.** Variance to budget by month. Each column is red when over budget by more than 1%, green when under by more than 1%, and grey when within 1%.
- **Bar chart.** Variance to budget by cost centre. A positive value means over budget. Bars have data labels and use the same colour rule.
- **Bar chart.** Variance to budget by account group. A positive value means over budget. Bars are sorted from highest to lowest, coloured by the same rule, and labelled. Dashed constant lines mark +1% and −1%.
- A colour key appears in the page footnote.

## Page 4: Inventory health

| Item | Detail |
|---|---|
| Purpose | Show how much stock is held, what it is worth, how fast it turns and how many days of sales it covers. |
| Audience | Warehouse Manager (own warehouse), Analyst, Finance Controller. Channel Managers see company-wide stock only. Turns and days on hand are not meant for Channel Managers. |
| Business questions | How much stock do we hold, and what is it worth? How fast does it turn? How many days of sales does it cover? Which warehouse holds the most value? |
| Required KPIs | Inventory value, Inventory turns (annualised), Days of inventory on hand. |
| Filters | Year, Month, Warehouse, Category. |
| Drill-downs | Category > SKU on the column chart. Not yet tested. |
| Acceptance criteria | AC-08 (the Warehouse Manager question on the warehouse with the most value and how fast it turns), AC-07 (warehouse inventory totals reconcile), AC-06 (own warehouse for the Warehouse Manager role). |
| Known limitations | The category to SKU drill is not tested. Turns and days on hand mix two scopes for a Channel Manager (see section 6). |

Current visuals:

- **KPI row.** Stock value (the focal tile), Inventory turns (annualised) and Days of inventory on hand, with a 2025 reference label on the last two.
- **Line chart.** Stock value by month, at month end.
- **Stacked bar chart.** Stock value by warehouse and category. Each category has a fixed colour. Each warehouse bar shows its total as a label.
- **Column chart.** Stock value by category at month end, sorted from highest to lowest, with a fixed colour per category and data labels in thousands.
- A footnote states that Channel Managers see company-wide stock and Warehouse Managers see their own warehouse.

## 5. Acceptance criteria summary

Analyst mapping of acceptance criteria to pages, derived from the UAT scenarios.

| ID | Used on pages |
|---|---|
| AC-02 | Page 1 (rejected-rows panel) |
| AC-03 | Pages 1 to 4 (UAT-01 to UAT-04) |
| AC-06 | Pages 1 to 4 (RLS checks, UAT-05 to UAT-10; Page 1 by UAT-09 and UAT-10) |
| AC-07 | Pages 1, 3 and 4 |
| AC-08 | Pages 2 to 4 |

## 6. Report-wide limitations

- The report is built in Power BI Desktop. The Power BI Service has not been tested, so publishing, scheduled refresh and RLS membership in the Service are unverified.
- Test users executive@ and analyst@ have not been run under View as. Their expected values are listed in [expected_values.md](../04-technical-implementation/powerbi/expected_values.md).
- Under the Channel Manager role, inventory turns and days on hand use channel-level cost of sales against company-wide stock. They show values that mix two scopes. On 2026-12-12 this view showed 0.96 for turns and 382.4 for days on hand. These two cards are not meant for Channel Managers.
- Month axis labels rotate when Power BI cannot fit them.
- UAT-01 to UAT-14 were re-run on 2026-12-12 and recorded as passing. One defect was found and fixed the same day: blank text for the unmapped user in UAT-10. The UAT-11 Channel Manager drill was not re-run.
- Slicers are not synced across pages. A selection on one page does not carry to another page.
- Revenue YoY % is blank for 2024, because there is no prior year in the data.
