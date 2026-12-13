# Business spec: Quillfern Home BI platform

Status: Plan and Build complete; UAT run 2026-12-12; no stakeholder sign-off (fictional case).

This is a case study about a fictional company. The data is synthetic. Every target, baseline and owner in these documents is an assumption until someone agrees to it.

## 1. Business question

How can a mid-size business turn raw sales, expense and inventory data into one trusted set of KPIs that managers use without asking an analyst?

## 2. Methodology

Waterfall-lite, 3 milestones: Plan, Build, Publish.

| Milestone | What it covers |
|---|---|
| Plan | These documents: business spec, KPI dictionary, model spec, dashboard requirements, AS-IS and TO-BE, UAT plan |
| Build | Generator, cleaning and star schema, KPI views, Power Query and DAX, RLS, self-check. The user does the Power BI Desktop clicks. |
| Publish | README, UAT results, one-page summary, GitHub repository |

## 3. Company profile (fictional)

| Item | Detail |
|---|---|
| Name | Quillfern Home (fictional; see decision D-01) |
| Type | Home-goods consumer brand |
| Products | About 60 SKUs in 4 categories. Category names are assumed (Kitchen, Bath, Living, Bedroom). |
| Channels | Online (direct to consumer), Wholesale (retail partners), Marketplace |
| Warehouses | East, West |
| Period | Jan 2024 to Dec 2025 (24 months) |
| Currency | USD only |
| Tax and shipping | Not in the data |

## 4. Stakeholders

| Stakeholder | Main question | KPIs they use | Decision the KPIs support |
|---|---|---|---|
| Executive | Is the business growing and making money? | Net revenue, Revenue YoY %, Gross margin %, Operating margin % | Where to put growth money; whether to keep or change a channel |
| Finance Controller | Are costs on plan, and where is margin going? | Operating expense, Expense variance %, Operating margin %, Net revenue | Which cost lines to challenge; when to re-forecast |
| Channel Manager | Is my channel selling, and is it getting goods back? | Net revenue, Gross Units Sold, Average order value, Return rate, Gross margin %, Revenue YoY % | Promotions, pricing and stock requests for the channel |
| Warehouse Manager | Is my warehouse holding the right stock? | Inventory value, Inventory turns, Days of inventory on hand, Gross Units Sold | Reorders, transfers between warehouses, clearing slow stock |
| Analyst | Can the numbers be trusted? | All KPIs; rejected-row count | Which data problems to fix at the source |

### Who signs off (RACI-lite, proposed)

A = approves, R = does the work, C = consulted, I = kept informed.

| Activity | Executive | Finance Controller | Channel Manager | Warehouse Manager | Analyst |
|---|---|---|---|---|---|
| Approve business question and scope | A | C | C | C | R |
| Approve KPI definitions | C | A | C | C | R |
| Approve RLS scope | I | A | C | C | R |
| Accept UAT results | A | C | C | C | R |
| Maintain model and data checks | I | I | I | I | A, R |

Sign-off status: none. No stakeholder has agreed to any row above. Each row is a proposal.

## 5. Data source

The data is synthetic. A seeded Python generator (`src/generate.py`, built in Build) writes the raw CSV files to `data/raw/`. The same seed gives the same files. The seed is 1 (`src/generate.py`).

| Raw table | One row is | Planted defects |
|---|---|---|
| sales_order_lines | One order line | Duplicate lines; returns as negative quantities; empty channel; SKU written with different case or spaces; SKU not in products (orphan) |
| products | One SKU | SKU written with different case or spaces |
| customers | One customer | None planned |
| gl_expenses | One expense ledger line | None planned |
| budget | One month, account and cost centre | None planned |
| inventory_month_end | One month-end, SKU and warehouse | None planned |
| user_access | One user and their scope | None planned |

The defects are planted on purpose, so the cleaning rules can be tested. Row counts are not known yet. They are reported in Build, after the generator runs.

Cleaning rules, as planned:
- SKU codes are trimmed and changed to one case.
- Duplicate sales lines are removed. Each removed line is counted in `rejected_rows` with the reason "duplicate".
- Sales lines with an empty channel are rejected, not guessed (assumption A-05).
- Sales lines with an unknown SKU are rejected.
- Returns stay in as negative lines.

## 6. Scope

In scope:
- The 12 KPIs in the KPI dictionary.
- A star schema: 4 fact tables, dimension tables and a row-level security (RLS) table.
- 3 RLS roles: Channel Manager, Warehouse Manager, Full Access.
- 4 report pages (see the dashboard requirements).
- Monthly data, Jan 2024 to Dec 2025.
- One self-check script and pytest tests.

Out of scope:
- Any live connection to a source system. The data comes from CSV files only.
- A revenue budget. Revenue targets sit in the KPI dictionary, not the model.
- Tax, shipping, cost of returns, currencies other than USD, forecasting.
- A customer page. The customer table is built, but no page uses it.
- Publishing to the Power BI Service and scheduled refresh.
- Page-level security. RLS controls rows only.
- Power BI Desktop clicks by Claude. The user does those.

## 7. Assumptions and constraints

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
| A-09 | Claude writes queries, measures and the model spec. The user does the Power BI Desktop build. | Constraint (project rules) |
| A-10 | Targets in the KPI dictionary are placeholders, not agreed. | Assumption |
| A-11 | A user with no mapping sees no sales, inventory, expense or budget. The Channel Manager and Warehouse Manager role filters both return no keys for that user (see the model spec, section 5). In Power BI Desktop this is tested in UAT-10, under both roles: View as with the role and Other user set to an unmapped address. Every visual should show blank or zero. Service caveat: in the Power BI Service, a user with no role sees nothing only if they are not a workspace Member, Contributor or Admin, because those roles bypass RLS. Report consumers should get Viewer access or an app. Not yet verified. | Desktop verified (UAT-10); Power BI Service not tested |
| A-12 | Full Access has no deny test by design, because the role is unrestricted. The Corporate-visibility gate (R-09) is tested from the other roles, in UAT-06. | Assumption |

## 8. Requirements

| ID | Requirement |
|---|---|
| R-01 | Net revenue and units by month, channel, warehouse, category and SKU |
| R-02 | Gross margin % and return rate |
| R-03 | Average order value and revenue year over year % |
| R-04 | Operating expense against budget, with variance % |
| R-05 | Operating margin % |
| R-06 | Inventory value, inventory turns and days of inventory on hand, at month end |
| R-07 | Channel Manager sees own channel sales, own channel cost-centre expense and all inventory |
| R-08 | Warehouse Manager sees own warehouse sales, own warehouse cost-centre expense and own warehouse inventory |
| R-09 | Corporate costs are visible only to Full Access |
| R-10 | A user with no mapping sees no data |
| R-11 | Rejected rows are excluded from every KPI and counted with a reason |
| R-12 | Totals reconcile across channels, warehouses and cost centres |
| R-13 | One command rebuilds everything. A report refresh needs only the FolderPath parameter changed. |
| R-14 | Slicers for year, month, channel, warehouse, category and cost centre |
| R-15 | Drill-down from category to SKU, and from account group to account |

## 9. Acceptance criteria

| ID | Criterion | How it is checked |
|---|---|---|
| AC-01 | Star schema totals (revenue, expense, inventory) equal the cleaned raw totals | `check.py` (Build) |
| AC-02 | Kept rows plus rejected rows equal raw rows | `check.py` (Build) |
| AC-03 | Every DAX measure matches its Python hand calculation within 1e-6 | `check.py` and `verify_export.py` (Build) |
| AC-04 | Report refreshes from CSV with only the FolderPath parameter changed | UAT-14 |
| AC-05 | `python run_all.py` rebuilds everything, with the same output for the same seed | Run twice and compare outputs (Build) |
| AC-06 | Each RLS test user matches the expected values in View as, including deny tests | UAT-05 to UAT-10 |
| AC-07 | Totals reconcile: channel revenue, warehouse revenue and inventory, and channel plus warehouse plus Corporate expense | UAT-13 and `check.py` |
| AC-08 | The manager questions below are answered from the report without an analyst | UAT-01 to UAT-12 |

Manager questions for AC-08:

| Question | Asked by |
|---|---|
| Which channel grew most against the same months last year? | Executive |
| Which category has the lowest gross margin %? | Executive, Channel Manager |
| Which cost centre is over budget, and by how much? | Finance Controller |
| Which warehouse holds the most inventory value, and how fast does it turn? | Warehouse Manager |
| Which SKUs have the highest return rate? | Channel Manager |

## 10. Decision log

| ID | Date | Decision |
|---|---|---|
| D-01 | 2026-12-11 | Brand name: Quillfern Home. Name check: two web searches were run by the documenter agent in this project on 2026-12-11. The first searched "Hearth & Loom" and found close names (Hearth & Timber Co., Linen & Hearth, Loom + Forge), so it was dropped. The second searched "Quillfern" and found no home-goods brand of that name. This is not a trademark or business-register check. |
| D-02 | Before this set | Returns are negative-quantity lines counted on their return date. Return rate = returned units ÷ Gross Units Sold, by return date. No tax or shipping. |
| D-03 | Before this set | The budget is expense only, at month, account and cost centre. Revenue targets sit in the KPI dictionary only. |
| D-04 | Before this set | Finance and Executive share the Full Access role. RLS controls rows, not pages. |
| D-05 | Before this set | Rejected rows are excluded from all KPIs and counted with a reason in a data-quality table. |

"Before this set" means the decision was already made in the approved plan. It was not made in this document set.

Next: [2. KPI dictionary](2-kpi-dictionary.md).
