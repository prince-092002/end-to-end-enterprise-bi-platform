# Validation

This folder shows how the Quillfern Home report was validated. Quillfern Home is a fictional company, and all data is synthetic. The report was checked at three levels. Each level tests something different, so a pass at one level does not prove the others.

## How the solution was validated

| Level | What it checks | What it does not check |
|---|---|---|
| 1. Automated checks | The star-schema totals, the KPI views and the row-level security scopes, recomputed from the raw files. 87 checks. Also 26 automated unit tests. | The checks do not run DAX. They do not open the Power BI file. |
| 2. DAX values in Power BI Desktop | The DAX measures, run in Power BI Desktop, compared with the expected values file. | It does not test the layout, slicers or drill-downs. |
| 3. User acceptance (UAT) scenarios | 14 scenarios covering the pages, the security roles, the slicers, the drill-downs, the data-quality counts and the CSV refresh. Run in Power BI Desktop with View as. | Not every drill-down or test user was re-run after the final visual changes. See the list in [uat-results.md](uat-results.md). |

Level 1 recomputes the figures in a separate calculation. It does not check the report's DAX. Level 2 checks the DAX against the expected values. Level 3 checks what a user sees.

## Headline results

| Level | Result | Date and source |
|---|---|---|
| 1. Automated checks | 87 of 87 pass | 2026-12-12 (UAT-13). Re-run 2026-12-13: 87 of 87 pass. See [data-quality-summary.md](data-quality-summary.md). |
| 1. Automated unit tests | 26 of 26 pass | Re-run 2026-12-13: 26 of 26 pass. |
| 2. DAX values in Power BI Desktop | Matched the expected values | 2026-12-12 (UAT-01, UAT-10, UAT-14). |
| 3. UAT scenarios | 14 of 14 recorded as Pass | 2026-12-12. See [uat-results.md](uat-results.md). |
| Row-level security | Pass for channel.online, warehouse.east, finance.controller and the no-mapping user | 2026-12-12. Five other test users were checked on 2026-12-11 only, or not at all. See [security-validation.md](security-validation.md). |

## Documents in this folder

- [uat-results.md](uat-results.md). Each scenario, its expected result, its actual result and its status, with the 2026-12-11 run merged in. Also lists what was not re-run.
- [traceability-matrix.md](traceability-matrix.md). Each requirement, the page or rule that delivers it, the scenarios that test it, and its status.
- [data-quality-summary.md](data-quality-summary.md). The cleaning rules, the 270 rejected rows by reason, and the automated reconciliation.
- [security-validation.md](security-validation.md). The three security roles, the test-user matrix and the limits of the security tests.
- [Dashboard showcase](../02-dashboard-showcase/README.md). The four pages, with screenshots.

## Limits

- The Power BI Service was not tested. Publishing, scheduled refresh and role membership in the Service are not validated.
- Two DAX checks are recorded with different counts. UAT-10 records a re-run of a 22-measure display-text query with data present, which gave the approved values. UAT-14 records a 15-value DAX check query, run before and after the refresh from a second data folder, with all 15 values identical. The records do not say whether the two are the same query.
- AC-05 (one command rebuilds everything): Not covered: no UAT scenario or check result. See [traceability-matrix.md](traceability-matrix.md).
- Some drill-downs and test users were not re-run after the final visual changes. The exact list is in [uat-results.md](uat-results.md).
- No stakeholder has signed off the results. The UAT plan records no independent sign-off.
