# Traceability matrix

Each requirement is linked only to the UAT scenarios that list it in their requirement column, and to the acceptance criteria (AC-xx) that the business requirements link to a check. Scenario results are in [uat-results.md](uat-results.md). Requirement text is in the [business requirements](../01-business-analysis/business-requirements.md).

Status key: **Covered** means the scenario passed for the stated scope. **Partly covered** means some of the requirement was not tested, and the gap is named.

| Requirement ID | Business requirement | Solution component (page, visual, model or rule) | Validation evidence (UAT IDs, automated checks) | Status |
|---|---|---|---|---|
| R-01 | Net revenue and units by month, channel, warehouse, category and SKU | Executive overview; Sales and margin; slicers | UAT-01 | Partly covered. UAT-01 tests whole-period and 2025 totals only. No scenario links R-01 to the monthly, warehouse, category or SKU views. |
| R-02 | Gross margin % and return rate | Sales and margin: gross margin by category, gross margin by channel, SKU return-rate table | UAT-01, UAT-02 | Covered for whole period and by category. |
| R-03 | Average order value and revenue year over year % | Sales and margin (AOV); Executive overview (revenue vs prior year) | UAT-01, UAT-12 | Covered. |
| R-04 | Operating expense against budget, with variance % | Expense vs budget: operating expense, budget, variance by cost centre | UAT-03 | Covered. |
| R-05 | Operating margin % | Executive overview (operating margin) | UAT-03 | Covered. |
| R-06 | Inventory value, inventory turns and days of inventory on hand, at month end | Inventory health: stock value, turns, days on hand | UAT-04 | Covered. The Channel Manager limit on turns and days is described in [security-validation.md](security-validation.md). |
| R-07 | Channel Manager sees own channel sales, own channel cost-centre expense and all inventory | Row-level security: Channel Manager role | UAT-05, UAT-06 | Covered for channel.online (2026-12-12). Wholesale and Marketplace users were checked on 2026-12-11 only. |
| R-08 | Warehouse Manager sees own warehouse sales, own warehouse cost-centre expense and own warehouse inventory | Row-level security: Warehouse Manager role | UAT-07, UAT-08 | Covered for warehouse.east (2026-12-12). The West user was checked on 2026-12-11 only. |
| R-09 | Corporate costs are visible only to Full Access | Row-level security: Channel and Warehouse roles exclude Corporate; Full Access has no filter | UAT-06, UAT-09 | Covered. Full Access has no deny test by design (A-12). |
| R-10 | A user with no mapping sees no data | Row-level security: no-mapping user under both manager roles | UAT-10 | Covered in Power BI Desktop. The Power BI Service was not tested (A-11). |
| R-11 | Rejected rows are excluded from every KPI and counted with a reason | Data-quality table; Executive overview (rejected rows by reason) | UAT-13 | Covered. |
| R-12 | Totals reconcile across channels, warehouses and cost centres | Data-quality checks | UAT-13 | Covered. |
| R-13 | One command rebuilds everything. A report refresh needs only the FolderPath parameter changed. | Report refresh from CSV | UAT-14 | Partly covered. The FolderPath refresh is covered. The "one command rebuilds everything" part (AC-05): Not covered: no UAT scenario or check result. |
| R-14 | Slicers for year, month, channel, warehouse, category and cost centre | Slicers on each page (see [dashboard showcase](../02-dashboard-showcase/README.md)) | UAT-12 | Partly covered. The six slicers exist, but not on every page: Year and Month appear on all four pages. Channel appears on Sales and margin only. Warehouse and Category appear on Sales and margin and Inventory health. Cost centre and Account group appear on Expense vs budget only, and Cost centre is not on the Executive overview. UAT-12 tested each slicer where it appears. |
| R-15 | Drill-down from category to SKU, and from account group to account | Sales and margin (category to SKU); Expense vs budget (account group to account) | UAT-11 | Partly covered. Bath category to SKU on Sales and margin was re-checked on 2026-12-13. Not re-checked: Administration to Account on Expense vs budget. Not tested: Category to SKU on Inventory health. Not re-run: the Channel Manager drill, and Cost centre to Month and Year to Quarter to Month. |

## Acceptance criteria without a UAT link

The business requirements list these acceptance criteria. None is linked to a UAT scenario in the requirement column, so they have no result in [uat-results.md](uat-results.md).

| AC ID | Criterion | Gap |
|---|---|---|
| AC-01 | Star schema totals (revenue, expense, inventory) equal the cleaned raw totals | Checked by the automated checks only. No UAT scenario is linked to it. |
| AC-03 | Every DAX measure matches its hand calculation within 1e-6 | The business requirements name the automated checks and a verification script as the check. The automated checks recompute KPIs from SQL views, not from DAX (see [data-quality-summary.md](data-quality-summary.md)). DAX values were compared with the expected values in Power BI Desktop under UAT-01 and UAT-10. No result for the verification script is recorded. |
| AC-05 | One command rebuilds everything, with the same output for the same seed | Run twice and compare outputs. Not covered: no UAT scenario or check result. |
