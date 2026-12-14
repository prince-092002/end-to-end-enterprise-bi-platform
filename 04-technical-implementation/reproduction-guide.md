# Reproduction guide

This guide rebuilds the data, runs the automated checks and tests, and then sets up the Power BI report. Run the commands from the `04-technical-implementation` folder.

## 1. Prerequisites

- Python, with the packages pinned in `requirements.txt`. The repository does not record a Python version.
- Power BI Desktop, current release. The release used for the build is not recorded.
- A copy of this repository on a local drive.

## 2. Rebuild the data and run the checks

Run these commands in order:

```
pip install -r requirements.txt
python run_all.py
python -m pytest -q
```

What each command does:

| Command | What it does | Expected result |
|---|---|---|
| `pip install -r requirements.txt` | Installs the pinned packages. | Installs without error. |
| `python run_all.py` | Generates the synthetic raw data (seed 1), builds `data/bi.db` from the SQL, writes the 13 CSV files and `powerbi/expected_values.md`, verifies the export, and runs the automated checks. It prints the headline figures and a hash of the output files. | The check step ends with `ALL 87 CHECKS PASS`. |
| `python -m pytest -q` | Runs the automated unit tests in `tests/`. | 26 tests pass. |

`run_all.py` overwrites `data/raw/`, `data/bi.db`, `powerbi/data/` and `powerbi/expected_values.md`. The same seed gives the same files.

The checks in `check.py` open the database read-only. They recompute each headline KPI from the raw files, compare the result with the SQL views, and assert that kept rows plus rejected rows equal the raw row count. They do not run DAX.

## 3. Open the report and set the data folder

The report reads its CSV files from the `FolderPath` parameter.

1. Open `powerbi/quillfern_bi.pbix` in Power BI Desktop.
2. Choose Home > Manage parameters.
3. Set `FolderPath` to your copy of the data folder, with the final backslash:

   ```
   <your copy>\04-technical-implementation\powerbi\data\
   ```

4. Choose Close & apply. Then choose Home > Refresh. The refresh should finish with no error.

The saved report points at `C:\QuillfernBI\data`; set FolderPath to your own copy.

If Power BI asks for credentials on a CSV query, choose Edit credentials > Connect. These are local files, so no password is needed.

Do not edit the CSV files. Opening them in Excel can change number and date formats, which breaks the type settings in `power_query.m`.

## 4. Rebuild the report from scratch

Use this outline only if you need to build the report again. The linked files hold the exact text.

1. **Theme.** Apply [powerbi/theme.json](powerbi/theme.json) (named "Quillfern Home Dark").
2. **Parameter.** Create the text parameter `FolderPath` as in section 3.
3. **Queries.** Create 13 queries, one for each block in [powerbi/power_query.m](powerbi/power_query.m). The names are `dim_date`, `dim_product`, `dim_channel`, `dim_warehouse`, `dim_account`, `dim_cost_center`, `dim_customer`, `fact_sales`, `fact_expense`, `fact_budget`, `fact_inventory`, `security_user_access` and `rejected_rows`. Mark `dim_date` as the date table, using its `date` column.
4. **Relationships.** Create 14 relationships, all many-to-one with single-direction filtering. Each fact table links to its dimensions on the key columns. The full list is in the entity diagram in [solution-architecture.md](solution-architecture.md#33-entity-diagram). Turn off automatic relationship detection first, and remove any relationship that is not in the list.
5. **Hierarchies and hidden keys.** Create the `Calendar` hierarchy on `dim_date` (year, quarter, year_month, date), the `Product` hierarchy (category, sku) and the `Account` hierarchy (account_group, account_name). Hide the key columns, and hide `security_user_access` from report view.
6. **Measures.** Create a table named `_Measures`. Load the 21 model measures from [powerbi/measures.dax](powerbi/measures.dax). Load the 25 display measures in one step from [powerbi/display_measures.tmdl](powerbi/display_measures.tmdl). Set each format string as listed in `measures.dax`.
7. **Roles.** Create three roles from [powerbi/rls_roles.dax](powerbi/rls_roles.dax): Channel Manager, Warehouse Manager and Full Access. Copy each filter expression exactly, including the `&&` operators.
8. **Pages.** Build four visible pages, in this order: Executive overview, Sales and margin, Expense vs budget and Inventory health. Each page has a title, an insight line from its `Insight` measure, a row of KPI cards and the charts listed below. A hidden page for the RLS check is also kept.

Page content:

| Page | Slicers | KPI cards | Main visuals |
|---|---|---|---|
| Executive overview | Year, Month | Net revenue, Revenue vs prior year, Gross margin, Operating margin, Expense vs budget | Net revenue by month vs prior year (line); net revenue by channel (bar); rejected rows card and table by reason |
| Sales and margin | Year, Month, Channel, Warehouse, Category | Net revenue, Gross units sold, Average order value, Return rate, Gross margin | Net revenue by channel; gross margin by channel; gross margin by category vs company average (column, drillable to SKU); SKU table sorted by return rate |
| Expense vs budget | Year, Month, Cost centre, Account group | Operating expense, Budget expense, Variance to budget | Variance by month (column); variance by cost centre (bar); variance by account group (bar, drillable to account) |
| Inventory health | Year, Month, Warehouse, Category | Stock value, Inventory turns, Days of inventory on hand | Stock value by month (line); stock value by warehouse and category (stacked bar); stock value by category (column, drillable to SKU) |

9. **Check.** Compare the cards with the expected values in section 5 before you trust the report.

## 5. Verify the values

[powerbi/expected_values.md](powerbi/expected_values.md) holds the expected value for each card, for the whole period, for 2025 and for January 2025. It also gives the figures by channel, category, cost centre and SKU, the stock by warehouse, the rejected rows by reason, and the RLS results for each test user. The file is generated from the data, so do not edit it by hand.

Key whole-period figures:

| Card | Whole period |
|---|---|
| Net Revenue | $9,148,983 |
| Gross Margin % | 44.0% |
| Operating Margin % | 13.4% |
| Expense Variance % | 1.5% |
| Inventory Value (Dec 2025) | $710,525 |
| Rejected Rows | 270 |

Card totals may differ from the sum of the per-user rows by $1, because the expected values are rounded to whole dollars.

Test each role with Modeling > View as. Tick the role, tick "Other user" and type the test user's email address (UPN). Compare each page with the matching row in the RLS table in `expected_values.md`. Untick both before you start the next row. The test users are fictional and use the domain quillfern.example.

For the two manager roles, `Rejected Rows` should show blank. The measure returns blank when its table is empty. A card showing 0 would be a finding.

## 6. Known technical limits

- Power BI Service has not been tested. This covers publishing, scheduled refresh and RLS role membership in the Service.
- The Power BI Desktop version used is not recorded.
- The divide-by-zero rule (blank result) has not been tested.
- Three display measures (`Gross Margin All Products`, `Category Colour`, `Gross Margin Bar Colour`) have not been checked with a DAX query.
- Revenue YoY % is blank at the whole period and for 2024, because there is no prior year. The Executive tile uses `Revenue YoY Display`, which shows 15.1% at the whole period.
- Under the Channel Manager role, Inventory Turns and Days of Inventory on Hand mix channel cost of sales with company-wide stock. The two cards are not meant for that role.
- The date-range slicer is not supported. Use the Year and Month dropdowns.
- Month labels on the line charts rotate. This is expected.
- Drill-downs not yet checked on the final visuals:
  - Year > Quarter > Month on the line chart.
  - Cost centre > Month on the expense bar chart.
  - Account group > Account on the account bar chart. This was tested on an earlier matrix, not on the current chart.
  - Category > SKU on the Inventory health column chart.
  - Category > SKU on the Sales and margin column chart was re-checked for one category only (Bath, 15 SKUs).
- The test users executive@quillfern.example and analyst@quillfern.example have not been run under View as. Their expected values match Full Access.
- The Channel Manager drill-down test was not re-run after the final build.
