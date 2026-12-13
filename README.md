# Quillfern Home: End-to-End Enterprise BI Platform

**Business question:** How can a mid-size business turn raw sales, expense and inventory data into one trusted set of KPIs that managers can use without asking an analyst?

This is a from-scratch portfolio project for Business Analyst, Data Analyst and BI roles. It covers the business side (requirements, KPI definitions, process maps, UAT) and the technical side (SQL, Python, Power Query, DAX, row-level security).

**Status:** The company is fictional and the data is synthetic. Nobody has signed off on the business documents. The business spec records that no stakeholder has agreed to the RACI table, and every KPI target is an assumed placeholder.

## Headline results

Figures are from `powerbi/expected_values.md`, which the export script writes from the project's own data. "Whole period" is Jan 2024 to Dec 2025, in USD.

| Measure | Result |
|---|---|
| Net revenue, 24 months | $9.15M ($9,148,983) |
| Revenue growth, 2025 vs 2024 | 15.1% |
| Gross margin | 44.0% |
| Operating margin | 13.4% |
| Operating expense vs budget | 1.5% over budget |
| Inventory value (Dec 2025 month-end) | $710,525 |
| Inventory turns (annualised, whole period Jan 2024 to Dec 2025) | 4.95 |
| Days of inventory on hand (whole period Jan 2024 to Dec 2025) | 73.8 |
| Rejected rows (data quality) | 270 |

## Screenshots

![Page 1: Executive overview](powerbi/screenshots/page1_executive_overview.png)
Page 1, Executive overview: revenue, margin, expense variance and data-quality count.

![Page 2: Sales and margin](powerbi/screenshots/page2_sales_and_margin.png)
Page 2, Sales and margin: revenue by channel, margin by category and channel, and return rate by SKU.

![Page 3: Expense vs budget](powerbi/screenshots/page3_expense_vs_budget.png)
Page 3, Expense vs budget: operating expense against budget, by cost centre.

![Page 4: Inventory health](powerbi/screenshots/page4_inventory_health.png)
Page 4, Inventory health: stock value, turns and days on hand, by month and warehouse.

Row-level security, shown with "View as" for each role:

![View as: Full Access](powerbi/screenshots/view_as_full_access.png)
Full Access sees company-wide totals, including the Corporate cost centre.

![View as: Channel Manager](powerbi/screenshots/view_as_channel_manager.png)
Channel Manager sees one channel's sales and its own cost centre. Stock stays company-wide.

![View as: Warehouse Manager](powerbi/screenshots/view_as_warehouse_manager.png)
Warehouse Manager sees one warehouse's sales, expense and stock.

Also included: `powerbi/screenshots/model_view.png` (the model view in Power BI Desktop) and `powerbi/screenshots/manage_roles.png` (the Manage roles dialog).

## Data

The data is synthetic. A seeded Python generator (`src/generate.py`, `SEED = 1`) writes the raw CSV files. The same seed gives the same files. The generator plants known defects so the cleaning rules can be tested: duplicate sales lines, returns as negative quantities, sales lines with an empty channel, SKU codes in mixed case or with spaces, and sales lines with a SKU that is not in the product list. The company has about 60 SKUs in four categories, two warehouses and three channels (Online, Wholesale, Marketplace).

## What is in the repo

| Path | What it does |
|---|---|
| `run_all.py` | One command. Generates the data, builds the database, exports the Power BI tables, verifies the export and runs the self-check. |
| `check.py` | The self-check. 87 assert-based checks. Rebuilds the totals from the raw files in pandas and compares them with the database and the KPI views. |
| `sql/` | `01_staging.sql` cleans the raw tables and rejects bad rows. `02_star.sql` builds the star schema. `03_kpis.sql` builds the KPI views. |
| `src/` | `generate.py` makes the synthetic data. `build_db.py` loads the CSVs into SQLite and runs the SQL. `kpi.py` holds the pandas hand calculations of every KPI and RLS filter. |
| `powerbi/` | The Power BI build. `build_guide.md` (how to build the report), `power_query.m` (queries and the FolderPath parameter), `measures.dax` and `display_measures.tmdl` (DAX measures), `rls_roles.dax` (row-level security), `theme.json`, `export_tables.py` (writes the CSVs and expected values), `verify_export.py` (checks the export), `expected_values.md` (the expected card values), `quillfern_bi.pbix` (the report), `data/` (the CSVs Power BI reads), `screenshots/`. |
| `business-documents/` | The six business documents (see below). |
| `data/raw/` | The synthetic raw CSV files. |
| `data/bi.db` | The SQLite database. Created by `run_all.py`. Git-ignored. |
| `tests/` | 26 pytest tests: cleaning, star schema keys, row-level security for each role, and blank display text. |
| `pytest.ini`, `requirements.txt` | Test settings and the pinned Python packages. |

## How to run

1. Install the packages in `requirements.txt`. The file pins `numpy` 2.4.2, `pandas` 3.0.2 and `pytest` 9.1.1. Tested with Python 3.12.2.

   ```
   pip install -r requirements.txt
   ```

2. Build everything and run the self-check:

   ```
   python run_all.py
   ```

3. Run the tests:

   ```
   python -m pytest -q
   ```

4. To open the report, open `powerbi/quillfern_bi.pbix` in Power BI Desktop. In Power Query, set the `FolderPath` parameter to the full path of your own copy of the folder, written as `<your-project-folder>\powerbi\data`. The saved file points at a placeholder folder, `C:\QuillfernBI\data`, until you change it. Only this parameter changes when the data moves.

## Verification

- `python run_all.py` is the one entry point. It rebuilds the data and runs `powerbi/verify_export.py` and `check.py`. `check.py` is the headline self-check: it reproduces the totals from the raw data in 87 checks.
- pytest (`python -m pytest -q`) gives 26 tests.
- The DAX measures are not executed by a script. They were confirmed in Power BI Desktop by a DAX query and by UAT on 2026-12-12. `verify_export.py` checks a Python mirror of the measures, not the DAX itself.

## Architecture

```
raw CSV (data/raw)
  -> SQLite staging      sql/01_staging.sql    cleaning; bad rows go to rejected_rows
  -> star schema         sql/02_star.sql       4 fact tables, dimensions, RLS table
  -> KPI views           sql/03_kpis.sql       the 12 KPIs
  -> CSV export          powerbi/export_tables.py -> powerbi/data/*.csv
  -> Power Query         powerbi/power_query.m  reads the CSVs through FolderPath
  -> DAX measures        powerbi/measures.dax, display_measures.tmdl
  -> Row-level security  powerbi/rls_roles.dax  dynamic, 3 roles
```

## Business documents

1. [Business spec](business-documents/1-business-spec.md): the business question, data source, scope, assumptions, requirements and acceptance criteria.
2. [KPI dictionary](business-documents/2-kpi-dictionary.md): the 12 KPIs, with definitions, formulas, owners and placeholder targets.
3. [Model spec](business-documents/3-model-spec.md): the star schema, relationships, DAX measure names and row-level security rules.
4. [Dashboard requirements](business-documents/4-dashboard-requirements.md): the four report pages, their visuals, slicers, drill paths and known limits.
5. [Process AS-IS and TO-BE](business-documents/5-process-as-is-to-be.md): today's monthly reporting process, the self-serve model, and the limits of that model.
6. [UAT plan](business-documents/6-uat-plan.md): 14 test scenarios with expected and actual results.

## Quality

- **Self-check (`check.py`):** 87 checks. All pass. Kept plus rejected rows equal the raw rows, and revenue, expense and inventory totals match the raw data. Each KPI matches its pandas hand calculation.
- **Export check (`powerbi/verify_export.py`):** checks the exported CSVs against the database and recomputes each measure in pandas. It does not run DAX.
- **Tests:** `python -m pytest -q` gives 26 passed (run 2026-12-13).
- **UAT:** 14 scenarios, all recorded as passed on 2026-12-12 in Power BI Desktop. Two drills were not re-run that day: the UAT-11 Channel Manager drill, and the Cost centre > Month and Year > Quarter > Month drills.
- **Defect found and fixed:** in UAT-10 (no-mapping user), the text measures showed broken fragments such as "Net revenue reached M". The text measures now return blank when their value is blank. A new test (`tests/test_display_blank.py`) covers this.

## Known gaps

- UAT drills not re-run on the dark build: the Channel Manager drill (UAT-11), and Cost centre > Month and Year > Quarter > Month.
- UAT-09 ran finance.controller only. executive@ and analyst@ were not run.
- The Power BI Service is out of scope and untested (assumption A-11). Row-level security was tested in Power BI Desktop only.
- The process baseline and target figures in `business-documents/5-process-as-is-to-be.md` are illustrative, not measured.

## Assumptions

From the business spec (section 7). Each one is a stated assumption, not a finding.

| ID | Assumption or constraint |
|---|---|
| A-01 | All data is synthetic. No employer, client or real company data is used. |
| A-02 | Each product has one standard unit cost, constant for the 24 months. |
| A-03 | The budget covers operating expense only. |
| A-04 | Inventory is shared across channels. It is kept per warehouse, not per channel. |
| A-05 | A sales line with an empty channel is rejected, not guessed. |
| A-06 | The four category names (Kitchen, Bath, Living, Bedroom) are assumed. |
| A-07 | Single currency (USD). No exchange rates. |
| A-08 | The database is SQLite. Reports are built in Power BI Desktop. |
| A-09 | Claude writes the queries, measures and model spec. The user does the Power BI Desktop build. |
| A-10 | Targets in the KPI dictionary are placeholders, not agreed. |
| A-11 | A user with no mapping sees no data. Desktop test: UAT-10 passed. Open item: the Power BI Service caveat (workspace Member, Contributor and Admin roles bypass row-level security) is not verified. |
| A-12 | Full Access has no deny test by design, because the role is unrestricted. The Corporate-visibility check is run from the other roles (UAT-06). |

Decisions from the decision log (section 10): returns are negative lines counted on their return date (D-02); the budget is expense only (D-03); Finance and Executive share the Full Access role, and row-level security controls rows, not pages (D-04); rejected rows are excluded from every KPI and counted by reason (D-05).

Scope exclusions: tax, shipping, currencies other than USD, forecasting, live connection to a source system, the Power BI Service, and scheduled refresh.

## Known limits

From the build guide (dark build):

- The month axis labels on the line charts rotate, because Power BI rotates labels it cannot fit.
- The "Revenue vs prior year" tile has no reference label.
- Under the Channel Manager role, the inventory turns and days cards mix channel COGS with company-wide stock. Those two cards are not meant for Channel Managers.
- The Page 4 warehouse chart is a horizontal stacked bar.

## Tools

- SQLite (staging, star schema and KPI views)
- Python with pandas (data generation, cleaning checks, export, tests)
- Power BI Desktop (Power Query M, DAX, TMDL, row-level security)
