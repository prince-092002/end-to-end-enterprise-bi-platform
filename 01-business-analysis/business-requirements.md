# Business requirements: Quillfern Home BI platform

This is a case study about a fictional company. The data is synthetic. No stakeholder has agreed to the requirements, KPI definitions, targets or baselines in this document. Each one is a proposal until someone agrees to it.

## 1. Executive summary

Quillfern Home is a fictional home-goods brand that sells through three channels (Online, Wholesale and Marketplace) and two warehouses (East and West). Its sales, expense, budget and inventory data sit in separate exports. Monthly reporting is built by hand in spreadsheets, and the copies disagree.

This case study defines one trusted set of 12 KPIs, built from one star-schema model. Managers see only their own rows through row-level security (RLS). They answer their own questions in one report without asking an analyst. The model covers January 2024 to December 2025 and is built from CSV files only.

The rest of this folder sets out the requirements, the stakeholders, the current and target processes, the KPI definitions and the dashboard requirements.

## 2. Business problem

Each month, analysts pull exports from the sales, ledger, budget and stock sources. They build a spreadsheet for each manager and email the files. Managers ask for changes, and each change makes a new copy. The copies disagree. Nobody knows which version is final. Managers argue about which numbers are right, and every new question goes back to an analyst.

The core question is: how can a mid-size business turn raw sales, expense and inventory data into one trusted set of KPIs that managers can use without asking an analyst?

The current-state detail is in [process-analysis.md](process-analysis.md).

## 3. Objectives

These objectives follow from the business question and from requirements R-01 to R-15.

1. Define each KPI once, so every manager sees the same number for the same question (see [kpi-dictionary.md](kpi-dictionary.md)).
2. Show each manager only their own channel, warehouse or cost centre (R-07 to R-10).
3. Count every rejected source row with its reason, and keep rejected rows out of every KPI (R-11).
4. Rebuild the data and checks with one command (R-13). Refresh the report from the CSV folder by changing only the FolderPath parameter (AC-04).
5. Let managers answer their common questions in the report (AC-08).

## 4. Scope

### In scope

- The 12 KPIs in the [KPI dictionary](kpi-dictionary.md).
- A star schema: 4 fact tables, dimension tables and a row-level security (RLS) mapping table.
- 3 RLS roles: Channel Manager, Warehouse Manager and Full Access.
- 4 report pages (see [dashboard-requirements.md](dashboard-requirements.md)).
- Monthly data, January 2024 to December 2025.
- Automated checks and automated unit tests for the model and the headline figures.

### Out of scope

- Live integrations. Any live connection to a source system. The data comes from CSV files only.
- Forecasting.
- Publishing to the Power BI Service, and scheduled refresh. The Power BI Service has not been tested.
- A revenue budget. Revenue targets sit in the KPI dictionary, not in the model.
- Tax, shipping, cost of returns, currencies other than USD.
- A customer page. The customer table is built, but no page uses it.
- Page-level security. RLS controls rows only.

## 5. Stakeholder needs

Five stakeholder roles use the report: Executive, Finance Controller, Channel Manager, Warehouse Manager and Analyst. Each has a main question, a set of KPIs and a decision that the KPIs support. In short, the Executive needs to know whether the business is growing and profitable. The Finance Controller needs to know whether costs are on plan. The Channel Manager needs to know whether the channel is selling and getting goods back. The Warehouse Manager needs to know whether the right stock is held. The Analyst needs to know whether the numbers can be trusted.

The full roles, questions, KPIs, decisions and data access are in [stakeholder-analysis.md](stakeholder-analysis.md).

## 6. Business requirements

### Sales and profitability

| ID | Requirement |
|---|---|
| R-01 | Net revenue and units by month, channel, warehouse, category and SKU |
| R-02 | Gross margin % and return rate |
| R-03 | Average order value and revenue year over year % |
| R-05 | Operating margin % |

### Expense and budget

| ID | Requirement |
|---|---|
| R-04 | Operating expense against budget, with variance % |

### Inventory

| ID | Requirement |
|---|---|
| R-06 | Inventory value, inventory turns and days of inventory on hand, at month end |

### Data quality and reconciliation

| ID | Requirement |
|---|---|
| R-11 | Rejected rows are excluded from every KPI and counted with a reason |
| R-12 | Totals reconcile across channels, warehouses and cost centres |

### Role-based access

| ID | Requirement |
|---|---|
| R-07 | Channel Manager sees own channel sales, own channel cost-centre expense and all inventory |
| R-08 | Warehouse Manager sees own warehouse sales, own warehouse cost-centre expense and own warehouse inventory |
| R-09 | Corporate costs are visible only to Full Access |
| R-10 | A user with no mapping sees no data |

### Interactive reporting

| ID | Requirement |
|---|---|
| R-14 | Slicers for year, month, channel, warehouse, category and cost centre |
| R-15 | Drill-down from category to SKU, and from account group to account |

### Reproducibility and refresh

| ID | Requirement |
|---|---|
| R-13 | One command rebuilds everything. A report refresh needs only the FolderPath parameter changed. |

## 7. Business rules (cleaning rules)

These rules are applied to the raw source tables before the star schema is built. Rejected rows are not guessed.

1. SKU codes are trimmed and changed to one case.
2. Duplicate sales lines are removed. Each removed line is counted in the rejected-rows table with the reason "duplicate".
3. Sales lines with an empty channel are rejected, not guessed (assumption A-05).
4. Sales lines with a SKU that is not in the product list are rejected, with the reason "unknown SKU".
5. Returns stay in as negative lines.

In the current data, 270 source rows are rejected: 120 duplicates, 90 empty channel and 60 unknown SKU. These counts are from the rejected-rows file, which has one row per rejected source row.

## 8. Acceptance criteria

| ID | Criterion | How it is checked |
|---|---|---|
| AC-01 | Star schema totals (revenue, expense, inventory) equal the cleaned raw totals | Automated checks |
| AC-02 | Kept rows plus rejected rows equal raw rows | Automated checks |
| AC-03 | Every DAX measure matches its independent hand calculation within 1e-6 | Automated checks recompute the figures from raw data. DAX values are compared with [expected_values.md](../04-technical-implementation/powerbi/expected_values.md) by running DAX queries in Power BI Desktop. |
| AC-04 | Report refreshes from CSV with only the FolderPath parameter changed | UAT-14 |
| AC-05 | One command rebuilds everything, with the same output for the same seed | Run twice and compare outputs. Not covered: no UAT scenario or check result. |
| AC-06 | Each RLS test user matches the expected values in View as, including deny tests | UAT-05 to UAT-10 |
| AC-07 | Totals reconcile: channel revenue, warehouse revenue and inventory, and channel plus warehouse plus Corporate expense | UAT-13 and automated checks |
| AC-08 | The manager questions below are answered from the report without an analyst | UAT-01 to UAT-12 |

Manager questions for AC-08:

| Question | Asked by |
|---|---|
| Which channel grew most against the same months last year? | Executive |
| Which category has the lowest gross margin %? | Executive, Channel Manager |
| Which cost centre is over budget, and by how much? | Finance Controller |
| Which warehouse holds the most inventory value, and how fast does it turn? | Warehouse Manager |
| Which SKUs have the highest return rate? | Channel Manager |

## 9. Assumptions

Type is either Assumption, Constraint or Decision.

| ID | Assumption or constraint | Type |
|---|---|---|
| A-01 | All data is synthetic. No employer, client or real company data is used. | Constraint |
| A-02 | Each product has one standard unit cost, constant for the 24 months. | Assumption |
| A-03 | The budget covers operating expense only. | Decision |
| A-04 | Inventory is shared across channels. It is kept per warehouse, not per channel. | Decision |
| A-05 | A sales line with an empty channel is rejected, not guessed. | Assumption |
| A-06 | The 4 category names are assumed. | Assumption |
| A-07 | Single currency (USD). No exchange rates. | Constraint |
| A-08 | The database is SQLite, following the Order to Cash project. Reports are built in Power BI Desktop. | Constraint |
| A-09 | The analyst writes the queries, measures and data model. The report is built in Power BI Desktop by the analyst. | Constraint (project rules) |
| A-10 | Targets in the KPI dictionary are placeholders, not agreed. | Assumption |
| A-11 | A user with no mapping sees no sales, inventory, expense or budget. The Channel Manager and Warehouse Manager role filters both return no keys for that user. In Power BI Desktop this is tested in UAT-10, under both roles, with an unmapped user in View as. Every visual should show blank or zero. Service caveat: in the Power BI Service, a user with no role sees nothing only if they are not a workspace Member, Contributor or Admin, because those roles bypass RLS. Report consumers should get Viewer access or an app. Not yet verified in the Power BI Service. | Desktop verified (UAT-10); Power BI Service not tested |
| A-12 | Full Access has no deny test by design, because the role is unrestricted. The Corporate-visibility gate (R-09) is tested from the other roles, in UAT-06. | Assumption |

## 10. Constraints

- The data is synthetic (A-01). Results describe the case study, not a real business.
- The model is SQLite and the report is built in Power BI Desktop (A-08).
- Single currency, USD, with no exchange rates (A-07).
- The report refreshes from CSV files, not from a live source system.
- The Power BI Service has not been tested. Publishing and scheduled refresh are out of scope.
- RLS controls rows only, not pages (A-11, A-12).

## 11. Success measures

Success is measured against the acceptance criteria in section 8 and the assumed baseline and targets in [process-analysis.md](process-analysis.md). The baseline figures are assumptions. They are not measured. The targets are not agreed.
