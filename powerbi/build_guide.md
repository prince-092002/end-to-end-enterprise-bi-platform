# Power BI build guide: Quillfern Home BI

This guide builds the report by hand in Power BI Desktop. It uses the files in `powerbi\`: `data\*.csv`, `power_query.m`, `measures.dax`, `rls_roles.dax`, `theme.json`, and `expected_values.md`.

## Status and limits

- The project does not record a Power BI Desktop version. Use the current release.
- This guide was written from the project files. The dark build (2026-12-12) was built and checked in Power BI Desktop. Section F records what was checked. Menu names follow Power BI Desktop's usual layout. If a name differs on your version, use the nearest match and note the difference in your UAT record.
- The data is fictional and synthetic. Test users use the fictional domain quillfern.example.
- Layout positions are in a 1920 x 1080 canvas (16:9). Where a position is not given, place the visual in the body area below the KPI strip (Y 316 and down) and set its size to fit.

## What you need

- Power BI Desktop, and the files listed above.
- The business rules are in `business-documents\3-model-spec.md` (model and RLS), `business-documents\4-dashboard-requirements.md` (pages), and `business-documents\6-uat-plan.md` (tests).

---

## A. Prepare

1. Nothing to copy. Power BI reads the CSVs straight from the project's `powerbi\data\` folder, so every build file stays in `powerbi\`. Find that folder's full path: in File Explorer, open `powerbi\data\`, click the address bar and copy the path. You need it in step 5.
2. Check that `powerbi\data\` holds these 13 files (run `python run_all.py` from the project folder if any are missing):
   - `dim_account.csv`, `dim_channel.csv`, `dim_cost_center.csv`, `dim_customer.csv`, `dim_date.csv`, `dim_product.csv`, `dim_warehouse.csv`
   - `fact_budget.csv`, `fact_expense.csv`, `fact_inventory.csv`, `fact_sales.csv`
   - `rejected_rows.csv`, `security_user_access.csv`
3. Open Power BI Desktop. Choose File > New report (a blank report).
4. Apply the theme: View > Themes > Browse for themes. Pick `powerbi\theme.json`. The theme is named "Quillfern Home Dark". It sets the page and visual background to #0B0A12 and #14121F, the border to #2A2740, the text to #F2F0FA (secondary text #B4B0CC), and the first colour to violet #A78BFA. The chart colours are the `dataColors` list in `theme.json`. Some visuals override these colours. Section F gives each override.

## B. Load the data

5. Open the Power Query Editor: Home > Transform data. Then create the folder parameter: Home > Manage parameters > New parameter.
   - Name: `FolderPath`
   - Type: Text
   - Current value: your data folder with the final backslash, for example `<project folder>\powerbi\data\` (the path you copied in step 1)
   - Click OK.
   - Do not paste the `FolderPath` block from `power_query.m` into a query. The block is a reference for the parameter's value only. Type the path into the parameter dialog.
6. Create one blank query for each table below. For each one:
   - Home > Transform data (opens the Power Query Editor), then New source > Blank query.
   - In the Power Query Editor, choose Home > Advanced editor.
   - Delete the text in the editor. Open `power_query.m` and copy the lines under that table's `// =====` banner, from `let` down to the line before the next banner. Paste them into the editor. The banner line itself is a comment and can be left in.
   - Click Done.
   - Right-click the query name in the Queries pane, choose Rename, and type the name in the table below.
7. The 13 queries, in the order of `power_query.m`:

   | Query name | Source file |
   |---|---|
   | dim_date | dim_date.csv |
   | dim_product | dim_product.csv |
   | dim_channel | dim_channel.csv |
   | dim_warehouse | dim_warehouse.csv |
   | dim_account | dim_account.csv |
   | dim_cost_center | dim_cost_center.csv |
   | dim_customer | dim_customer.csv |
   | fact_sales | fact_sales.csv |
   | fact_expense | fact_expense.csv |
   | fact_budget | fact_budget.csv |
   | fact_inventory | fact_inventory.csv |
   | security_user_access | security_user_access.csv |
   | rejected_rows | rejected_rows.csv |

8. Home > Close & apply. The date table is marked later, in step 13.
9. If a query shows a yellow "credentials" bar, choose Edit credentials > Connect. Do not type any password. These are local files.
10. Check the loaded tables in the Fields pane. There should be 13 tables. Check that the table names match the list in step 7.

## C. Model

11. Delete relationships that Power BI created on its own.
    - Turn off automatic detection first: File > Options and settings > Options > Current file > Data load. Clear "Autodetect new relationships after data is loaded". Click OK.
    - Model view. If any lines connect tables, select each line and press Delete. Keep only the 14 relationships in step 12.
12. Create the relationships below. Drag the many-side column onto the one-side column, then double-click the line and check the settings:
    - Cardinality: Many to one (*:1)
    - Cross-filter direction: Single
    - Active: Yes
    - Relationships from the spec, in the same order as `business-documents\3-model-spec.md` section 3:

    | # | From (many side) | To (one side) |
    |---|---|---|
    | 1 | fact_sales[date_key] | dim_date[date_key] |
    | 2 | fact_sales[product_key] | dim_product[product_key] |
    | 3 | fact_sales[channel_key] | dim_channel[channel_key] |
    | 4 | fact_sales[warehouse_key] | dim_warehouse[warehouse_key] |
    | 5 | fact_sales[customer_key] | dim_customer[customer_key] |
    | 6 | fact_expense[date_key] | dim_date[date_key] |
    | 7 | fact_expense[account_key] | dim_account[account_key] |
    | 8 | fact_expense[cost_center_key] | dim_cost_center[cost_center_key] |
    | 9 | fact_budget[date_key] | dim_date[date_key] |
    | 10 | fact_budget[account_key] | dim_account[account_key] |
    | 11 | fact_budget[cost_center_key] | dim_cost_center[cost_center_key] |
    | 12 | fact_inventory[date_key] | dim_date[date_key] |
    | 13 | fact_inventory[product_key] | dim_product[product_key] |
    | 14 | fact_inventory[warehouse_key] | dim_warehouse[warehouse_key] |

    Not related on purpose:
    - `dim_cost_center` is not linked to `dim_channel` or `dim_warehouse`. The link is an attribute (`linked_channel_key`, `linked_warehouse_key`).
    - `security_user_access` has no relationship. The RLS rules read it directly.
    - `rejected_rows` has no relationship.
    - `dim_customer` has no page use in this version, but its relationship to `fact_sales` stays, as the spec lists it.
13. Mark the date table: in the Fields pane, select `dim_date`. Table tools > Mark as date table. Date column: `date`. Click OK.
14. Hierarchies (for drill-down). In the Data pane, right-click the first column of a hierarchy and choose Create hierarchy. Name it. Then right-click each other column in the order below and choose Add to hierarchy.
    - `dim_date` hierarchy "Calendar": `year`, `quarter`, `year_month`, `date`. Use `year_month` for the Month level. It sorts in time order without a sort step.
    - `dim_product` hierarchy "Product": `category`, `sku`.
    - `dim_account` hierarchy "Account": `account_group`, `account_name`.
    - No hierarchy for `dim_cost_center`. The Page 3 cost-centre drill uses the bar chart's own axis levels (step 44).
15. Hide keys and the security table from report view. Right-click each column and choose Hide in report view. Hide these columns:
    - `date_key` in `dim_date`, `fact_sales`, `fact_expense`, `fact_budget`, `fact_inventory`
    - `product_key` in `dim_product`, `fact_sales`, `fact_inventory`
    - `channel_key` in `dim_channel`, `fact_sales`
    - `warehouse_key` in `dim_warehouse`, `fact_sales`, `fact_inventory`
    - `customer_key` in `dim_customer`, `fact_sales`
    - `account_key` in `dim_account`, `fact_expense`, `fact_budget`
    - `cost_center_key` in `dim_cost_center`, `fact_expense`, `fact_budget`
    - `linked_channel_key` and `linked_warehouse_key` in `dim_cost_center`
    - `channel_key` and `warehouse_key` in `security_user_access`
    - Hide the whole table `security_user_access` in report view. Right-click the table > Hide in report view.
    - Hiding keys does not change relationships or RLS.

## D. Measures

16. Create the measures table. Home > Enter data. Name: `_Measures`. Add one column named `Dummy` with one blank row. Click Load. Right-click the `Dummy` column and choose Hide in report view.
17. Create the measures. The 21 KPI measures (folders Sales, Expense, Inventory, Data quality) are created by hand as below. The 25 display measures (`Folder: Display`) are loaded in one step: open TMDL view, start a new script tab, paste all of `powerbi\display_measures.tmdl` and click Apply (it uses `createOrReplace` with `ref table _Measures`, so existing measures are kept). The editor flags `[Latest Year]` as unknown before Apply; that is expected. To create a measure by hand:
    - Select `_Measures` in the Fields pane, then choose Modeling > New measure.
    - Copy from the measure name line down to the blank line. Do not copy the `//` lines.
    - Paste into the formula bar and press Enter.
    - Put the measure in the display folder named by the `// ===== Folder:` line above its group. The 25 measures in `Folder: Display` go in the folder Display. Select the measure, then in the Properties pane set Display folder.
    - Note: `measures.dax` lists a home table in square brackets for each measure. Every measure goes in `_Measures`. The DAX references are explicit, so the home table does not change results.

18. Set each format. Select the measure, then Measure tools > Format. Use the format string from `measures.dax`:

    | Folder | Measure | Format string |
    |---|---|---|
    | Sales | Net Revenue | $#,##0 |
    | Sales | Gross Units Sold | #,##0 |
    | Sales | Returned Units | #,##0 |
    | Sales | Return Rate % | 0.0% |
    | Sales | Orders | #,##0 |
    | Sales | Average Order Value | $#,##0.00 |
    | Sales | COGS | $#,##0 |
    | Sales | Gross Margin % | 0.0% |
    | Sales | Net Revenue Prior Year | $#,##0 |
    | Sales | Revenue YoY % | 0.0% |
    | Expense | Operating Expense | $#,##0 |
    | Expense | Budget Expense | $#,##0 |
    | Expense | Expense Variance % | 0.0% |
    | Expense | Operating Margin % | 0.0% |
    | Inventory | Inventory Value | $#,##0 |
    | Inventory | Average Inventory | $#,##0 |
    | Inventory | Months in Filter | 0 |
    | Inventory | Days in Filter | 0 |
    | Inventory | Inventory Turns (annualised) | 0.00 |
    | Inventory | Days of Inventory on Hand | 0.0 |
    | Data quality | Rejected Rows | #,##0 |

    The 25 measures in `Folder: Display` need no format string, except `Latest Year` (0), `Revenue YoY Display` (0.0%) and `Gross Margin All Products` (0.0%, a percentage; this format is not yet checked in Power BI). The rest return text or hex colour codes. After the load, a DAX query returned the original 22 at their expected values (2026-12-12). The three measures added on 2026-12-13 (`Gross Margin All Products`, `Category Colour`, `Gross Margin Bar Colour`) are not yet checked in a DAX query.

19. Check the model before you build the pages. Put these cards on a scratch page and compare with `expected_values.md`, whole period column:
    - Net Revenue: $9,148,983
    - Gross Margin %: 44.0%
    - Rejected Rows: 270
    - Revenue YoY %: blank (the Executive tile uses Revenue YoY Display, which shows 15.1% at the whole period; see step 28)

## E. Row-level security

20. Modeling > Manage roles > Create. Create three roles. Use the exact role names below.
21. Role "Channel Manager". Add these tables, then type the DAX filter for each one. Paste exactly as in `powerbi\rls_roles.dax`, under the matching `// Table:` line:
    - `dim_channel`: `[channel_key] IN CALCULATETABLE ( VALUES ( security_user_access[channel_key] ), security_user_access[user_upn] = USERPRINCIPALNAME (), security_user_access[role] = "Channel" )`
    - `dim_cost_center`: the `[cost_center_type] = "Channel" && [linked_channel_key] IN CALCULATETABLE (...)` expression from `rls_roles.dax`
    - `dim_warehouse`: the `NOT ISEMPTY ( FILTER ( security_user_access, ... ) )` expression from `rls_roles.dax`
    - `rejected_rows`: `FALSE ()`
    - Do not add `fact_inventory`. It has no filter.
22. Role "Warehouse Manager". Add these tables, using `rls_roles.dax`:
    - `dim_warehouse`: the `[warehouse_key] IN CALCULATETABLE (...)` expression
    - `dim_cost_center`: the `[cost_center_type] = "Warehouse" && [linked_warehouse_key] IN CALCULATETABLE (...)` expression
    - `rejected_rows`: `FALSE ()`
23. Role "Full Access". Create the role with no table filters. Do not add any table.
24. Check the roles. Each expression must match `rls_roles.dax` character for character, including the `&&` operators and the `security_user_access` references. Click Save.
25. Save a screenshot of the Manage roles dialog (see section H).

## F. Pages

The report has four visible pages and one hidden RLS check page. Rename the default page to `Executive overview`, add three more pages, and delete any scratch page you made in step 19. Name them exactly as below. The RLS check page is kept for UAT. Hide it (right-click the page tab > Hide page). The page navigator does not show hidden pages.

The theme (step 4) and the measures (step 17) must already be in place before you build these pages.

Set each page to 1920 x 1080 (16:9) (Format page > Canvas settings). The page background is #0B0A12 (from the theme "Quillfern Home Dark").

**Every page (header, insight line, navigator, slicers, KPI row, footnote)**
- Brand text: `Quillfern Home` at X 24, Y 20.
- Page title text box: X 24, Y 62, W 900, H 66. Title text is set in each page's first step below.
- Insight line: X 16, Y 118, W 1300, H 44. One sentence, bound to the page's Insight measure (named in each page step). The sentence updates with the slicers.
- Page navigator: X 1096, Y 16, W 792, H 56. Four pill buttons. The selected page is violet #A78BFA.
- Slicers: dropdown style, 196 x 64, at Y 80. Right-aligned at X 860, 1068, 1276, 1484 and 1692 (positions are the left edges). Five-slicer pages use all five positions. Four-slicer pages use 1068 to 1692. The Executive overview uses only 1484 and 1692.
- KPI row: one new-card visual at X 16, Y 160, W 1888, H 152. The tiles are the card's fields. Panel #14121F, border #2A2740, corner radius 14, no divider. The focal tile (the first tile on each page) has a violet #A78BFA border.
- Reference labels: each tile shows a "2025: x" text measure under its value (the latest year, set by `Latest Year`). Turn the label title off.
- Footnote: X 24, Y 1020, W 1872, H 44. 10 pt. Background off. The page steps give the text.

**Page 1: Executive overview**

26. Title: `Executive overview`. Insight line bound to `Insight Overview`. Footnote text: `Data: Jan 2024 to Dec 2025. Unit: USD.`
27. Slicers: Year (`dim_date[year]`) at X 1484. Month (`dim_date[year_month]`) at X 1692. The Month slicer uses `year_month` so that `2025-12` means Dec 2025.
28. KPI row. Tiles, in this order:

    | Measure | Tile title | Value | Reference label |
    |---|---|---|---|
    | Net Revenue (focal) | Net revenue | $9.15M (Callout Cards, display units Millions, 2 decimals) | Net Revenue Latest (2025: $4.90M) |
    | Revenue YoY Display | Revenue vs prior year | 15.1% | none (known limit below) |
    | Gross Margin % | Gross margin | 44.0% | Gross Margin Latest |
    | Operating Margin % | Operating margin | 13.4% | Operating Margin Latest |
    | Expense Variance % | Expense vs budget | 1.5% | Expense vs Budget Text ($2.80M vs $2.76M budget) |

    The "Revenue vs prior year" tile uses `Revenue YoY Display`, not `Revenue YoY %`. At the whole period it shows 15.1% (latest year against the year before). `Revenue YoY %` itself stays blank at the whole period.

29. Line chart: X 24, Y 328, W 1188, H 680. X-axis: `dim_date[year_month]` at month level, so each point is one month. Values: Net Revenue and Net Revenue Prior Year. Net Revenue has area shading at 88% transparency. Prior year is grey #9AA5B1 and dashed. Legend on. Title: `Net revenue by month vs prior year`. The month labels rotate (known limit below).
30. Bar chart: X 1228, Y 328, W 668, H 392. Y-axis `dim_channel[channel_name]`. Values: Net Revenue. Data labels on. Title: `Net revenue by channel`.
31. Data quality:
    - Card: X 1228, Y 736, W 236, H 272. Field: Rejected Rows. Title: `Data quality`. Expected: 270 at the whole period and for 2025.
    - Table: X 1476, Y 736, W 420, H 272. Columns: `rejected_rows[reason]` and Rejected Rows. Title: `Rejected rows by reason`. Total row off. Data bars on Rejected Rows.
    - No raw rows are shown (only count and reason, rule R-11).

**Page 2: Sales and margin**

32. Title: `Sales and margin`. Insight line bound to `Insight Sales`. Footnote text: `Data: Jan 2024 to Dec 2025. Unit: USD.`
33. Five slicers at X 860, 1068, 1276, 1484 and 1692, left to right. Fields: Year (`dim_date[year]`), Month (`dim_date[year_month]`), Channel (`dim_channel[channel_name]`), Warehouse (`dim_warehouse[warehouse_name]`), Category (`dim_product[category]`).
34. KPI row. Tiles, in this order:

    | Measure | Tile title | Value | Reference label |
    |---|---|---|---|
    | Net Revenue (focal) | Net revenue | $9.15M | Net Revenue Latest |
    | Gross Units Sold | Gross units sold | 161,455 (display units None, 0 decimals) | Gross Units Latest (2025: 85,601) |
    | Average Order Value | Average order value | $374.91 | Average Order Value Latest |
    | Return Rate % | Return rate | 5.6% | Return Rate Latest |
    | Gross Margin % | Gross margin | 44.0% | Gross Margin Latest |

35. Bar chart: Y-axis `dim_channel[channel_name]`. Values: Net Revenue. Data labels on. Title: `Net revenue by channel`. Position: not recorded for the dark build. Place it as in `page2_sales_and_margin.png`.
36. Bar chart: Y-axis `dim_channel[channel_name]`. Values: Gross Margin %. Data labels on. Title: `Gross margin % by channel`. This replaces the earlier "Gross units sold by channel" chart. Position: as in the screenshot. Net Revenue and Gross Margin % are not on the same axis.
37. Clustered column chart (replaces the earlier matrix, 2026-12-13). X-axis: `dim_product` > Product (Category > SKU), drillable. Y-axis: Gross Margin %. Sort descending. Column colour: field value `Gross Margin Bar Colour` (violet, or amber #FBBF24 when below the all-product margin; Living in the build). Add a constant line on the Y-axis with value from `Gross Margin All Products` (44.0% for the whole period): grey, dashed, with a data label. Data labels on. Title: `Gross margin by category vs company average (dashed)`. Position: as in the screenshot.
38. Table: Columns `dim_product[sku]`, Gross Units Sold, Return Rate %, Gross Margin %. Title: `SKU performance, highest return rate first`. Sort by Return Rate % descending. Data bars in dark violet on Return Rate %. Font colour rule: field value `Return Rate Colour` (red at 11% or more). Total row on. Position: as in the screenshot.

**Page 3: Expense vs budget**

39. Title: `Expense vs budget`. Insight line bound to `Insight Expense`.
40. Four slicers at X 1068, 1276, 1484 and 1692, left to right. Fields: Year (`dim_date[year]`), Month (`dim_date[year_month]`), Cost centre (`dim_cost_center[cost_center_name]`), Account group (`dim_account[account_group]`).
41. KPI row. Tiles, in this order:

    | Measure | Tile title | Value | Reference label |
    |---|---|---|---|
    | Operating Expense | Operating expense | $2.80M (display units Millions, 2 decimals) | Operating Expense Latest (2025: $1.48M) |
    | Budget Expense | Budget expense | $2.76M (display units Millions, 2 decimals) | Budget Expense Latest (2025: $1.46M) |
    | Expense Variance % (focal) | Variance to budget | 1.5% | Expense vs Budget Text |

42. Column chart: "Variance to budget by month". X-axis `dim_date[year_month]`. Values: Expense Variance %. Each column is coloured by the field value rule `Variance Colour`. Replaces the earlier monthly line. Title: `Variance to budget by month`. Position: as in the screenshot.
43. Bar chart: Y-axis `dim_cost_center[cost_center_name]`. Values: Expense Variance %. Data labels on. Bars coloured by `Variance Colour` (red over budget by more than 1%, green under by more than 1%, grey within 1%). Title: `Variance to budget by cost centre (+ = over budget)`. Position: as in the screenshot.
44. Drill path: Cost centre > Month, built on the bar chart in step 43. This is the same as before: the Y-axis already holds `cost_center_name`. Drag `dim_date[year_month]` below it in the Y-axis well. Turn on the drill-down toggle and the expand-one-level icon in the visual header. Check that clicking a cost-centre bar drills to its months. Not tested on the dark build (2026-12-12). Record the result in the UAT record.
45. Clustered bar chart (replaces the earlier matrix, 2026-12-13). Y-axis: `dim_account` > Account (Account group > Account), drillable. X-axis: Expense Variance %. Sort descending. Bar colour: field value `Variance Colour`. Add constant lines on the X-axis at +1% and -1%: dashed, width 1. Data labels on. Title: `Variance to budget by account group (+ = over budget)`. Position: as in the screenshot.
46. The Cost centre slicer changes only the expense and budget visuals on this page. The three tiles, the column chart and the two bar charts (steps 43 and 45) are the only visuals on this page. Operating Margin % is on Page 1 only.
    - Footnote text: `Colour key: red = over budget by more than 1%; grey = within ±1%; green = under budget by more than 1%. Data: Jan 2024 to Dec 2025. Unit: USD.`

**Page 4: Inventory health**

47. Title: `Inventory health`. Insight line bound to `Insight Inventory`.
48. Four slicers at X 1068, 1276, 1484 and 1692, left to right. Fields: Year (`dim_date[year]`), Month (`dim_date[year_month]`), Warehouse (`dim_warehouse[warehouse_name]`), Category (`dim_product[category]`).
49. KPI row. Tiles, in this order:

    | Measure | Tile title | Value | Reference label |
    |---|---|---|---|
    | Inventory Value (focal) | Stock value | $710,525 (display units None, 0 decimals) | none |
    | Inventory Turns (annualised) | Inventory turns (annualised) | 4.95 | Inventory Turns Latest (2025: 4.89) |
    | Days of Inventory on Hand | Days of inventory on hand | 73.8 | Days of Inventory Latest (2025: 74.6) |

    UAT-04 checks the titles Stock value, Inventory turns and Days of inventory on hand, and the footnote.

50. Line chart: X-axis `dim_date[year_month]`. Values: Inventory Value. Violet line. Title: `Stock value by month (month-end)`. Each month shows its own month-end value. Position: as in the screenshot.
51. Stacked bar chart: Y-axis `dim_warehouse[warehouse_name]`. Legend `dim_product[category]`. Values: Inventory Value. Series colours set by hand: Bath #5A91D0, Bedroom #2FA58C, Kitchen #B8609A, Living #CC744A. Data labels in thousands. Total labels at the bar end ($363K East, $347K West). Title: `Stock value by warehouse and category`. Position: as in the screenshot.
52. Clustered column chart (replaces the earlier matrix, 2026-12-13). X-axis: `dim_product` > Product (Category > SKU), drillable. Y-axis: Inventory Value. Sort descending. Column colour: field value `Category Colour` (Bath #5A91D0, Bedroom #2FA58C, Kitchen #B8609A, Living #CC744A). Data labels in thousands, 0 decimals. Title: `Stock value by category (month-end)`. Do not add `fact_inventory[units_on_hand]` as an implicit sum: it adds every month-end in the filter together, not the stock at one month-end. Position: as in the screenshot.
53. Footnote text (one box, same position as the other pages): `Data: Jan 2024 to Dec 2025. Unit: USD. Channel Managers see company-wide stock; Warehouse Managers see their own warehouse.`
54. Under the Channel Manager role, inventory turns and days on hand use channel COGS against company-wide stock. In the build check they show 0.96 and 382.4. This is existing model behaviour (limit in the model spec, section 5). The two cards are not meant for Channel Managers. No extra visual is needed.

### Drill-down check

55. Page 1 line chart: check the Year > Quarter > Month drill only if you set the axis to the Calendar hierarchy (step 14). The dark build's line chart uses `year_month` labels, and its drill was not tested on the dark build (2026-12-12).
56. Page 2 (Category > SKU): in the column chart (step 37), drill a category to its SKUs. Tested on 2026-12-12 on the former matrix (Bath). Re-checked on 2026-12-13 on the column chart: Bath shows its 15 SKUs, QF-B01 at 51.5%, matching the SKU table.
57. Page 3 (Account group > Account): in the bar chart (step 45), drill an account group to its accounts. Tested on 2026-12-12 on the former matrix (Administration). Not re-checked on the new bar chart (2026-12-13).
58. Page 4 (Category > SKU): in the column chart (step 52), drill a category to its SKUs. Not yet tested on the chart.

### Known limits (dark build)

- The month axis labels on the line charts rotate. Power BI rotates category labels it cannot fit. This is expected.
- The "Revenue vs prior year" tile has no reference label.
- Under the Channel Manager role, the inventory turns and days cards mix channel COGS with company-wide stock (step 54).
- The Page 4 warehouse chart is a horizontal stacked bar.
- UAT-01 to UAT-14 were re-run on the dark build on 2026-12-12 and all pass. One defect (blank text for the UAT-10 unmapped user) was found and fixed the same day. Not re-run: the UAT-11 Channel Manager drill, and the Cost centre > Month and Year > Quarter > Month drills. See the status note in `business-documents\6-uat-plan.md`.

## G. Verify

59. Home > Refresh. Check that it finishes with no error.
60. Compare the cards and tables with `powerbi\expected_values.md`. Card totals may differ from the sum of the per-user rows by $1, because the expected values are rounded to whole dollars. Then set Year 2025 and Month Jan on each page and compare with the January 2025 section of `powerbi\expected_values.md`.
    - Whole period: clear all slicers. Compare with the "Whole period" column.
    - Year 2025: set Year to 2025 and clear Month. Compare with the "Year 2025" column.
    - Other sections in `expected_values.md` (by channel, by category, by cost centre, by SKU, stock by warehouse, rejected rows by reason) are for the same filters.
61. Test each role with Modeling > View as. For each row, do the following:
    - Tick the role named in the row.
    - Tick "Other user" and type the user's email address (the UPN).
    - Open each page and compare the cards with the row in the RLS table in `expected_values.md`.
    - Untick the role and the Other user before you start the next row.
62. RLS test rows, copied from the "RLS test users, whole period" table in `powerbi\expected_values.md`. Use View as with the role shown. Inventory Value is the Dec 2025 value. For Channel Managers it is company-wide, so the same figure appears for all three. "(blank)" is written as in `expected_values.md`.

    | User | Role | Net Revenue | Gross Units Sold | Operating Expense | Budget Expense | Inventory Value (Dec 2025) | Rejected Rows |
    |---|---|---|---|---|---|---|---|
    | channel.online@quillfern.example | Channel Manager | $1,977,713 | 31,967 | $321,423 | $299,100 | $710,525 | (blank) |
    | channel.wholesale@quillfern.example | Channel Manager | $5,454,802 | 102,456 | $396,059 | $411,080 | $710,525 | (blank) |
    | channel.marketplace@quillfern.example | Channel Manager | $1,716,468 | 27,032 | $309,929 | $291,750 | $710,525 | (blank) |
    | warehouse.east@quillfern.example | Warehouse Manager | $4,715,282 | 83,407 | $533,010 | $520,360 | $363,169 | (blank) |
    | warehouse.west@quillfern.example | Warehouse Manager | $4,433,700 | 78,048 | $479,724 | $488,330 | $347,356 | (blank) |
    | finance.controller@quillfern.example | Full Access | $9,148,983 | 161,455 | $2,798,708 | $2,757,290 | $710,525 | 270 |
    | executive@quillfern.example | Full Access | $9,148,983 | 161,455 | $2,798,708 | $2,757,290 | $710,525 | 270 |
    | analyst@quillfern.example | Full Access | $9,148,983 | 161,455 | $2,798,708 | $2,757,290 | $710,525 | 270 |
    | unmapped.user@quillfern.example | Channel Manager | (blank) | (blank) | (blank) | (blank) | (blank) | (blank) |
    | unmapped.user@quillfern.example | Warehouse Manager | (blank) | (blank) | (blank) | (blank) | (blank) | (blank) |

    The unmapped user is tested under each manager role, one at a time (UAT-10). Every visual is expected to be blank.
63. Rejected Rows for the managers and the unmapped user. `expected_values.md` says blank. The measure uses COUNTROWS over an empty table, which returns BLANK (Microsoft Learn, COUNTROWS (DAX), Remarks), so the card should show (Blank). If it shows 0 instead, record that as a UAT finding. Do not change the measure.
64. Record results. The user records results, not Claude. Open `business-documents\6-uat-plan.md`. Each test has an "Actual result" column (column 6) and a "Pass or fail" column (column 7). Fill both for UAT-01 to UAT-14. The expected results are in `powerbi\expected_values.md`.
    The UAT plan's status note records the 2026-12-12 re-run on the dark build (all pass). Read it before you record results.

## H. Screenshots and save

65. Save these files in `powerbi\screenshots\`:
    - `page1_executive_overview.png` (Page 1, all slicers cleared)
    - `page2_sales_and_margin.png` (Page 2, all slicers cleared)
    - `page3_expense_vs_budget.png` (Page 3, all slicers cleared)
    - `page4_inventory_health.png` (Page 4, all slicers cleared, footnote visible, as saved)
    - `model_view.png` (Model view, showing all tables and relationships)
    - `manage_roles.png` (the Manage roles dialog with the three roles)
    - `view_as_channel_manager.png` (View as, Channel Manager role, channel.online@quillfern.example)
    - `view_as_warehouse_manager.png` (View as, Warehouse Manager role, warehouse.east@quillfern.example)
    - `view_as_full_access.png` (View as, Full Access role, finance.controller@quillfern.example)
66. To take a screenshot: View > Fit to page. Close the Filters pane. Press Win+Shift+S and capture the whole canvas. Check that the footer is visible.
67. Save the report as `powerbi\quillfern_bi.pbix`. File > Save as. Choose the `powerbi` folder and type `quillfern_bi.pbix`.

## I. Troubleshooting

1. **Credentials prompt on a CSV query.** Choose Edit credentials > Connect. Do not enter a password. These are local files. If the prompt keeps returning, check that `FolderPath` points to the project's `powerbi\data\` folder.
2. **FolderPath missing a backslash.** The M code trims the final backslash and adds one back, so a missing backslash should not break loading. If you see a "file not found" error, check the folder path itself, not the backslash. The path must point at the folder that holds the 13 CSV files.
3. **Type error on `date_key` or another column.** The CSV may have been opened and saved in Excel. Excel can change number or date formats. Copy the CSV files again from `powerbi\data\` and refresh. Do not edit the CSV files. The M code expects `date_key` as a whole number such as `20240101`.
4. **"Ambiguous relationship" or a second path error.** Automatic detection may have created a relationship you did not add. Check the model view. Delete any relationship that is not in the 14 rows of step 12. Then refresh.
5. **Revenue YoY % and Net Revenue Prior Year are blank.** This is expected at the whole period and for 2024, because there is no prior year. `Revenue YoY %` stays blank at the whole period. The Executive tile "Revenue vs prior year" uses `Revenue YoY Display`, which shows 15.1% at the whole period and is blank when Year 2024 is selected (`expected_values.md`, Display measures).
6. **View as shows all data, or no data.** In View as, tick the role and tick "Other user" with the test email. If the role is not ticked, the view does not apply the role filter, so you see the full data. Tick both each time.

## Notes on the spec

- The Page 3 drill "Cost centre > Month" is built from the bar chart's own axis levels (step 44), not from a separate hierarchy.
- `expected_values.md` says Rejected Rows is blank for managers. COUNTROWS returns BLANK for an empty table, so the card should show blank. See step 63.
