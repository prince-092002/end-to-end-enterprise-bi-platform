# Enterprise Business Intelligence & Reporting Transformation

Quillfern Home | Business Analysis & Business Intelligence Case Study

Quillfern Home is a fictional company. The data is synthetic. The scenario is illustrative.

## How to read this repository

| Reader | Reading path |
|---|---|
| Recruiter | Overview, business problem, objectives, dashboards, key findings, recommendations (this README), then [02-dashboard-showcase/README.md](02-dashboard-showcase/README.md) |
| BA hiring manager | Requirements and scope, stakeholders, AS-IS vs TO-BE, then [traceability matrix](03-validation/traceability-matrix.md) and [UAT results](03-validation/uat-results.md) |
| Technical interviewer | [Solution architecture](04-technical-implementation/solution-architecture.md), data model, [SQL](04-technical-implementation/sql/), [DAX measures](04-technical-implementation/powerbi/measures.dax), [validation](03-validation/README.md), [reproduction guide](04-technical-implementation/reproduction-guide.md) |

![Page 1: Executive overview](02-dashboard-showcase/screenshots/page1_executive_overview.png)

*Page 1, Executive overview: revenue, margin, expense variance and data-quality count.*

## 1. Project overview

Quillfern Home is a home-goods brand with about 60 products in four categories (Kitchen, Bath, Living and Bedroom). It sells through three channels (Online, Wholesale and Marketplace) and ships from two warehouses (East and West). The data covers January 2024 to December 2025 in USD.

In the assumed current process, sales, ledger, budget and stock data are exported and combined by hand each month. Each manager receives a separate workbook, and the same KPI can be calculated differently in each file.

This project replaces that process with one data model, one set of KPI definitions and one Power BI report. Each manager sees only their own channel or warehouse.

The functions covered are:

- **Sales:** revenue, units, margin, returns and average order value.
- **Finance:** operating expense against budget, and operating margin.
- **Inventory:** stock value, inventory turns and days of stock on hand.

The solution supports these decisions:

- Where to put growth effort, and whether to keep or change a channel.
- Which cost lines to challenge, and when to re-forecast.
- Which SKUs or categories need a pricing or returns review.
- Reorders, transfers between warehouses and clearing slow stock.

## 2. Business problem

In the assumed current process, sales, expense, budget and inventory data sit in separate exports.

| Problem | Consequence | Affects |
|---|---|---|
| Sales, expense, budget and inventory data come from separate exports | Data has to be combined before anyone can read it | Efficiency |
| Spreadsheets are consolidated by hand each month | Errors are easy to make and hard to trace | Trust, efficiency |
| KPI definitions differ between files | Managers argue about which number is right instead of acting on it | Decisions, trust |
| Several report versions circulate at once | Nobody is sure which version is final | Trust |
| Managers send repeated requests to analysts | Analyst time goes on repeat requests instead of analysis | Efficiency |
| Access depends on who receives the email | Managers can see figures outside their scope | Trust |

## 3. Objectives

1. Define each KPI once, so every manager sees the same number for the same question (see [kpi-dictionary.md](01-business-analysis/kpi-dictionary.md)).
2. Show each manager only their own channel, warehouse or cost centre (R-07 to R-10).
3. Count every rejected source row with its reason, and keep rejected rows out of every KPI (R-11).
4. Rebuild the data and checks with one command (R-13). Refresh the report from the CSV folder by changing only the FolderPath parameter (AC-04).
5. Let managers answer their common questions in the report (AC-08).

These are goals. The results are in [Business value](#13-business-value).

## 4. Business context and stakeholders

### Company profile

| Item | Detail |
|---|---|
| Industry | Home-goods consumer brand (fictional) |
| Business model | Direct to consumer (Online), retail partners (Wholesale) and a third-party Marketplace |
| Product categories (4) | Kitchen, Bath, Living, Bedroom. The category names are assumed. |
| Channels (3) | Online, Wholesale, Marketplace |
| Warehouses (2) | East, West |
| Period | January 2024 to December 2025 (24 months) |
| Data sources | Nine synthetic CSV extracts: sales order lines, products, customers, general ledger expenses, budget, accounts, cost centres, month-end inventory and user access |

### Stakeholders

| Stakeholder | Business need |
|---|---|
| Executive | Decide where growth money goes, and whether to keep or change a channel. |
| Finance Controller | Decide which cost lines to challenge, and when to re-forecast. |
| Channel Manager | Run promotions, pricing and stock requests for the channel. |
| Warehouse Manager | Decide reorders, transfers between warehouses and clearing slow stock. |
| Analyst | Confirm the numbers can be trusted, and fix data problems at source. |

These roles are scenario-based. No interviews were held, and no stakeholder has agreed to these needs or to the proposed sign-off table in the [stakeholder analysis](01-business-analysis/stakeholder-analysis.md).

## 5. Requirements and scope

The 15 requirements (R-01 to R-15) fall into seven groups.

| Group | Requirements | Count |
|---|---|---|
| Sales and profitability | R-01 to R-03, R-05 | 4 |
| Expense and budget | R-04 | 1 |
| Inventory | R-06 | 1 |
| Data quality and reconciliation | R-11 to R-12 | 2 |
| Role-based access | R-07 to R-10 | 4 |
| Interactive reporting | R-14 to R-15 | 2 |
| Reproducibility and refresh | R-13 | 1 |
| **Total** | | **15** |

Main exclusions:

- A live connection to a source system. The data comes from CSV files only.
- Tax, shipping, the cost of returns, currencies other than USD, and forecasting.
- A customer page. The customer table is modelled, but no page uses it.
- Publishing to the Power BI Service and scheduled refresh.
- Page-level security. Row-level security controls rows only.
- A revenue budget. Revenue targets sit in the KPI dictionary, not the model.

Full requirements and acceptance criteria: [Business requirements](01-business-analysis/business-requirements.md).

## 6. AS-IS vs TO-BE

### AS-IS (assumed current process)

```mermaid
flowchart LR
    A[Source exports] --> B[Manual spreadsheet consolidation]
    B --> C[Multiple reports]
    C --> D[Email distribution]
    D --> E[Discrepancies and repeated requests]
    E --> B
```

### TO-BE (proposed)

```mermaid
flowchart LR
    A[Source data] --> B[Data validation]
    B --> C[Central data model]
    C --> D[Standard KPIs]
    D --> E[Role-based dashboards]
    E --> F[Self-service analysis]
```

| Area | AS-IS | TO-BE |
|---|---|---|
| Source of numbers | Many spreadsheets | One model |
| KPI definitions | Set in each file | Set once, in the KPI dictionary |
| Access | Whoever receives the email | Row-level security by user |
| Requests | Emailed to an analyst | Answered in the report (AC-08) |
| Refresh | Rebuilt by hand | Refreshed from the CSV folder, with only the FolderPath parameter changed (AC-04) |

Full process analysis, including the assumed baseline: [Process analysis](01-business-analysis/process-analysis.md).

## 7. Analytical approach

| Stage | What was done | Why | Deliverable |
|---|---|---|---|
| 1. Business framing | Defined the business question, scope, exclusions, assumptions and decisions | Keeps the build tied to the decisions managers make | [Business requirements](01-business-analysis/business-requirements.md) |
| 2. Stakeholders and process | Mapped stakeholder needs and the AS-IS and TO-BE reporting process | Shows where effort and errors sit today | [Stakeholder analysis](01-business-analysis/stakeholder-analysis.md), [Process analysis](01-business-analysis/process-analysis.md) |
| 3. KPI and requirement definition | Set 12 KPIs with one formula each, and 8 acceptance criteria | One definition ends the argument about which number is right | [KPI dictionary](01-business-analysis/kpi-dictionary.md), [Dashboard requirements](01-business-analysis/dashboard-requirements.md) |
| 4. Data design and cleaning | Generated synthetic raw data with known defects, wrote cleaning rules and built the star schema | Cleaning rules can only be tested when the defects are known. Bad rows are counted, not guessed. | [SQL](04-technical-implementation/sql/) |
| 5. Model and report build | Built KPI views, Power Query steps, DAX measures, row-level security and four report pages | Each number is defined once, in the model | [Measures](04-technical-implementation/powerbi/measures.dax), [Row-level security](04-technical-implementation/powerbi/rls_roles.dax), [Report](04-technical-implementation/powerbi/quillfern_bi.pbix) |
| 6. Validation | Ran automated checks and unit tests, ran 14 UAT scenarios, and checked DAX results in Power BI Desktop | Confirms that totals reconcile and that each role sees only its own scope | [Validation](03-validation/README.md) |

## 8. Solution architecture

```mermaid
flowchart TD
    A[Source data: CSV extracts] --> B[SQL transformation and validation]
    B --> C[Dimensional model: star schema]
    C --> D[KPI layer: 12 KPIs]
    D --> E[Power BI reporting]
    E --> F[Business decisions]
```

| Component | Role in this project |
|---|---|
| SQLite | Staging, star schema and KPI views |
| SQL | Cleaning rules, dimensional model and KPI definitions |
| Power Query | Reads the exported tables through one folder parameter |
| DAX | Measures for the report |
| Power BI Desktop | Report build and testing |
| Row-level security | Limits each user to their own channel or warehouse |

The star schema has four fact tables, dimension tables and a row-level security table. The raw data was produced by a seeded synthetic data generator written in Python.

Full design: [Solution architecture](04-technical-implementation/solution-architecture.md).

## 9. Dashboard showcase

The report has four pages. The table lists each page, its purpose, its audience and its screenshot. The questions each page answers, its findings and its drill limits are in the [dashboard showcase](02-dashboard-showcase/README.md). The figures are in sections 10 and 11.

| Page | Purpose | Audience | Screenshot |
|---|---|---|---|
| 1. Executive overview | Revenue, growth, margin, expense variance and the data-quality count | Executive, Finance Controller | [page1_executive_overview.png](02-dashboard-showcase/screenshots/page1_executive_overview.png) |
| 2. Sales and margin | Revenue, margin and returns by channel, category and SKU | Channel Manager, Executive | [page2_sales_and_margin.png](02-dashboard-showcase/screenshots/page2_sales_and_margin.png) |
| 3. Expense vs budget | Operating expense against budget, by cost centre | Finance Controller | [page3_expense_vs_budget.png](02-dashboard-showcase/screenshots/page3_expense_vs_budget.png) |
| 4. Inventory health | Stock value, inventory turns and days of stock on hand, by month and warehouse | Warehouse Manager, Analyst | [page4_inventory_health.png](02-dashboard-showcase/screenshots/page4_inventory_health.png) |

## 10. Business performance snapshot

Simulated business performance (synthetic data, USD)

| Measure | Value | Period |
|---|---|---|
| Net revenue | $9,148,983 | January 2024 to December 2025 |
| Net revenue, 2025 | $4,895,065 | 2025 |
| Revenue growth | 15.1% | 2025 vs 2024 |
| Gross margin | 44.0% (44.7% in 2025) | Whole period, with 2025 shown |
| Operating margin | 13.4% | Whole period |
| Operating margin, 2025 | 14.6% | 2025 |
| Operating expense vs budget | 1.5% over budget | Whole period |
| Inventory value | $463,726 (January 2025) to $710,525 (December 2025) | Month-end |

These figures describe the synthetic data. They do not show that the reporting solution caused any change.

## 11. Key findings

These findings describe what the data shows. They do not establish causes. Each one needs the information listed before any action is taken.

### Wholesale margin

- **What the data shows:** Wholesale is 59.6% of net revenue ($5,454,802) and has the lowest channel gross margin, 39.4%. Marketplace is 51.4% and Online is 49.9%.
- **Why it matters:** Wholesale carries the largest share of revenue, so its margin has the most weight in the company's 44.0% gross margin.
- **Risk or opportunity:** more Wholesale volume at this margin adds less gross margin per dollar. A margin gain here would affect the largest share of revenue.
- **Information needed before acting:** Wholesale price lists, discount terms and cost to serve. The data has one standard unit cost per product (assumption A-02, see [section 14](#14-data-quality-governance-and-validation)), so it cannot show whether cost differs by channel.

### Living category margin

- **What the data shows:** Living has the lowest category gross margin, 38.7%. Bath is 51.4%, Kitchen 47.5% and Bedroom 44.7%.
- **Why it matters:** Living is 5.3 points below the company's 44.0% gross margin. That gap is the one to explain before any pricing decision.
- **Risk or opportunity:** if price or cost is the issue, margin could be recovered. If a few SKUs drive the result, a SKU-level review is needed first.
- **Information needed before acting:** price and cost by SKU in Living, and the price history for each SKU.

### SKU QF-S05 returns

- **What the data shows:** QF-S05 has the highest return rate, 15.4%. The next highest are QF-B13 at 13.9% and QF-B03 at 13.0%. The overall return rate is 5.6%. Returns are counted on their return date.
- **Why it matters:** at 15.4%, QF-S05 returns almost three times the overall rate, and every returned unit reduces the net revenue the SKU keeps.
- **Risk or opportunity:** if a product or channel issue is behind the returns, fixing it would recover revenue.
- **Information needed before acting:** return reasons, the channel of each return and customer feedback. None of these is in the data. The cost of returns is out of scope.

### Online and Marketplace cost-centre overspend

- **What the data shows:** Online is 7.5% over budget and Marketplace 6.2% over. East is 2.4% over, and Corporate 1.6% over. West is 1.8% under and Wholesale 3.7% under. Total operating expense is 1.5% over budget.
- **Why it matters:** these are the two largest overspends by percentage, and both are channel cost centres. Overspend lowers the operating margin the company keeps, which is 13.4% over the period.
- **Risk or opportunity:** continued overspend would keep pulling operating margin down.
- **Information needed before acting:** the budget phasing, expense lines by account, and an explanation from each cost-centre owner. The budget covers operating expense only (decision D-03). The assumed target of within 5% of budget is a placeholder, not an agreed target.

### Inventory build-up

- **What the data shows:** stock value rose from $463,726 in January 2025 to $710,525 in December 2025. Over the whole period, inventory turned 4.95 times a year and covered 73.8 days. For 2025 alone, the figures are 4.89 turns and 74.6 days.
- **Why it matters:** stock value rose by about 53% during 2025, which ties up more cash. Slow stock also becomes harder to sell.
- **Risk or opportunity:** the data does not show whether the build-up was planned. If it was not, a reorder or purchasing review may be needed. Carrying costs are not in the data.
- **Information needed before acting:** the purchase plan, planned and actual stock by warehouse, and stock age by SKU. The assumed target of at least 4 turns a year is a placeholder, not an agreed target.

## 12. Recommendations

These are recommendations. None has been implemented, and no savings are estimated. Owners are proposed. No stakeholder has agreed to them.

| Finding | Implication | Recommended action | Proposed owner |
|---|---|---|---|
| 1. Wholesale has the lowest channel margin on about 60% of revenue | Wholesale is 59.6% of revenue at a 39.4% margin, so its pricing decisions affect the largest share of revenue | Review Wholesale pricing and discounts before adding Wholesale volume | Executive (decision), Channel Manager for Wholesale |
| 2. Living has the lowest category margin, 38.7% | Pricing and sourcing decisions on Living start from a margin 5.3 points below the company's 44.0% | Review the cost and price of Living products, starting with a SKU view | Finance Controller, with Executive |
| 3. QF-S05 returns 15.4% of units | Net revenue kept on QF-S05, and the returns trend that Channel Managers track for their SKUs | Find the cause of the QF-S05 returns, using return reasons | Channel Managers, with Analyst |
| 4. Online cost centre (+7.5%) and Marketplace cost centre (+6.2%) are over budget | Operating margin (13.4% over the period) and the budget decisions for the two cost centres | Ask both cost centres to explain the overspend against the budget phasing. Target within 5% of budget (assumed). | Finance Controller, with cost-centre owners |
| 5. Stock value rose to $710,525 by December 2025 | Cash tied up in stock, and the Warehouse Manager's reorder, transfer and clearance decisions | Check whether the build-up was planned. Target at least 4 turns a year (assumed). | Warehouse Manager, with Finance Controller |

## 13. Business value

### 13.1 Delivered capabilities

- A four-page Power BI report on one data model, with 12 KPIs, each with one definition.
- Three access roles, tested with deny tests (section 14). 270 rejected source rows, counted by reason and excluded from every KPI.
- 14 acceptance scenarios, recorded as passed on 2026-12-12.

### 13.2 Proposed improvements (assumed baseline to target)

The baselines are assumptions, not measured values. The targets are proposed. None is agreed.

| Measure | Assumed baseline | Target |
|---|---|---|
| Working days to publish the monthly pack | 5 | 1 |
| Analyst hours on monthly reporting | 30 | 6 |
| Ad-hoc requests to analysts each month | 12 | 3 |
| Spreadsheet versions in circulation each month | 4 | 1 |

## 14. Data quality, governance and validation

### Controls

| Control | What it does |
|---|---|
| Cleaning rules | Trims and standardises SKU codes. Removes duplicate sales lines. Rejects sales lines with an empty channel or an unknown SKU. Keeps returns as negative lines. |
| Rejected-row log | Counts each rejected row by reason. No row is guessed. |
| Automated checks | Recompute the totals from the raw data and compare them with the model. Kept rows plus rejected rows equal raw rows. |
| Automated unit tests | Cover cleaning, star-schema keys, row-level security for each role, and blank display text |
| Row-level security | Limits each manager to their own rows. A user with no mapping sees no data. Deny tests cover both manager roles and that user. Full Access has no deny test by design. |
| User acceptance testing | 14 scenarios, covering the report, the roles, drill-downs, slicers and the data refresh |

### Results

| Result | Value |
|---|---|
| Automated checks | 87 |
| Automated unit tests | 26 |
| UAT scenarios recorded as passed (2026-12-12) | 14 |
| Rejected source rows | 270 (120 duplicates, 90 empty channel, 60 unknown SKU) |
| Access roles with tests | 3 |

The automated checks recompute the figures independently. They do not run DAX. The DAX measures were checked by running DAX queries in Power BI Desktop and comparing the results with the expected values in [expected_values.md](04-technical-implementation/powerbi/expected_values.md).

One defect was found during UAT (UAT-10). Display text measures showed broken fragments for a user with no mapping. The text measures now return blank when their value is blank. A test covers this.

### Limitations

- Drills: the Bath to SKU drill on Sales and margin was re-checked on 2026-12-13. The Administration to Account drill on Expense vs budget was not re-checked, and the Category to SKU drill on Inventory health was not tested.
- Also not re-run: the UAT-11 drill under the Channel Manager role, the Cost centre to Month drill, and the Year to Quarter to Month drill.
- Test users executive@ and analyst@ were not run under View as.
- The Power BI Service was not tested: publishing, scheduled refresh and row-level security membership are unverified. No production deployment has been made.
- Under the Channel Manager role, the inventory turns and days-on-hand measures combine channel cost of goods with company-wide stock. Those two measures are not meant for Channel Managers.
- AC-05 (one command rebuilds everything with the same output) has no recorded UAT scenario or check result, so R-13 is partly covered.
- Each product has one standard unit cost, constant for 24 months, so cost differences by channel are not visible in the data (assumption A-02).
- The budget covers operating expense only (decision D-03).
- Inventory is shared across channels and kept per warehouse.
- A sales line with an empty channel is rejected, not guessed.

Full validation: [Validation summary](03-validation/README.md).

## 15. Deliverables

| Area | Deliverable | Link |
|---|---|---|
| Folder guides | Business analysis | [01-business-analysis/README.md](01-business-analysis/README.md) |
| | Dashboard showcase | [02-dashboard-showcase/README.md](02-dashboard-showcase/README.md) |
| | Validation | [03-validation/README.md](03-validation/README.md) |
| | Technical implementation | [04-technical-implementation/README.md](04-technical-implementation/README.md) |
| Key documents | Business requirements | [business-requirements.md](01-business-analysis/business-requirements.md) |
| | KPI dictionary | [kpi-dictionary.md](01-business-analysis/kpi-dictionary.md) |
| | UAT results | [uat-results.md](03-validation/uat-results.md) |
| | Solution architecture | [solution-architecture.md](04-technical-implementation/solution-architecture.md) |
| Power BI report | Report file | [quillfern_bi.pbix](04-technical-implementation/powerbi/quillfern_bi.pbix) |

## 16. Skills demonstrated

**Business Analysis**
- Business requirements with 15 numbered requirements and 8 acceptance criteria.
- Stakeholder analysis, and a proposed sign-off model.
- AS-IS and TO-BE process mapping, with an assumed baseline.
- KPI definitions and dashboard requirements.
- User acceptance test design and results.

**Business Intelligence**
- Power BI report design across four pages, with slicers and drill-downs.
- DAX measures and Power Query steps.
- Row-level security for three roles, with deny tests.

**Data Analytics**
- SQL for staging, star-schema tables and KPI views.
- Data transformation rules, with rejected rows counted by reason.
- Dimensional modelling.
- Performance analysis of margin, returns, budget variance and inventory turns.
- Synthetic data generation with a seeded script.

**Quality and Governance**
- Reconciliation checks from raw data to the model.
- Automated unit tests for cleaning, keys, security and display logic.
- Access control and access testing.
- Documented assumptions, limitations and open items.
