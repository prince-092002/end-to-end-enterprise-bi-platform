# Data-quality summary

The data is synthetic and was generated with planted defects, so the cleaning rules can be tested. The raw files are in the project data folder. The cleaning rules are in the [business requirements](../01-business-analysis/business-requirements.md) (business rules section). The KPI definitions are in the [KPI dictionary](../01-business-analysis/kpi-dictionary.md).

## Cleaning rules

| Rule | What it does | Why |
|---|---|---|
| SKU codes trimmed and upper-cased | Removes spaces and makes case consistent in sales, products and inventory. | The raw files write the same SKU in different ways. |
| Duplicate sales lines removed | Each removed line is kept in the rejected-rows table with the reason "duplicate". | Duplicate lines would double-count revenue. |
| Empty channel rejected | A sales line with no channel is rejected, not guessed (assumption A-05). | Every kept sales line must belong to one channel. |
| Unknown SKU rejected | A sales line whose SKU is not in the product list is rejected and recorded with the reason "unknown SKU". | Cost and margin cannot be calculated without a product. |
| Returns kept | Returns stay in as negative lines, counted on their return date (decision D-02). | Return rate and net revenue need them. |

Rejected rows are excluded from every KPI and counted with a reason (decision D-05, requirement R-11).

## Rejected-rows audit

| Reason | Rows rejected |
|---|---|
| Duplicate | 120 |
| Empty channel | 90 |
| Unknown SKU | 60 |
| **Total** | **270** |

Source: the Executive overview page, which reads the rejected-rows table, and the expected values file. The same counts appear in [uat-results.md](uat-results.md) (UAT-13).

Raw sales rows: 46,086. Kept rows 45,816 plus rejected rows 270 equal the raw rows.

## Reconciliation approach

The automated checks rebuild the headline figures from the raw files, separately from the cleaning steps used to build the report. They then compare each result with the database and the KPI views. Each comparison has a tolerance of 1e-6. The checks are grouped as follows.

| Group | Checks | What is compared |
|---|---|---|
| Sales rows and rejected reasons | 9 | Kept plus rejected equals raw; row counts by reason; rejected row IDs match the raw row numbers; expense, budget and inventory row counts equal raw. |
| Totals | 5 | Net revenue, cost of goods sold, operating expense, budget expense and inventory value, each against the raw total. |
| Headline KPIs by period | 48 | Twelve KPIs for four periods: whole period, 2024, 2025 and January 2025. |
| January 2025 detail | 3 | Prior-year net revenue, average inventory and month-end inventory value for January 2025. |
| Totals reconcile across roles | 5 | Channel revenue and warehouse revenue sum to the company total; warehouse inventory sums to the total; channel, warehouse and Corporate expense and budget sum to the company totals. |
| Manager scopes tied to raw by name | 15 | For each of the five manager users: revenue, expense and inventory match the raw figures for that channel or warehouse. A swapped key mapping fails this check. |
| No-mapping user | 2 | A user with no mapping sees no sales, inventory, expense or budget, under both manager roles. |

Group counts are from the checks file. The total of 87 is the sum of those groups.

**Result.** 87 of 87 checks pass. This result is recorded in UAT-13 (2026-12-12). Re-run on 2026-12-13: 87 of 87 checks pass, and 26 of 26 automated unit tests pass.

**What the checks do not do.** The automated checks do not run DAX. They recompute the KPIs from the raw data, using the SQL views in the database. The DAX measures are checked separately, in Power BI Desktop, by comparing their values with the expected values file (see [uat-results.md](uat-results.md), UAT-01 and UAT-10).

## Controls on KPI consistency

- **One definition per KPI.** Each KPI is defined once in the KPI dictionary and once in the model's measures. The model design is in [solution-architecture.md](../04-technical-implementation/solution-architecture.md).
- **Divide by zero shows blank.** A ratio shows blank when its denominator is zero (see [solution-architecture.md](../04-technical-implementation/solution-architecture.md)).
- **Expected values are generated, not typed.** The expected values file is generated from the data files, and its header says not to edit it by hand.
- **Desktop check against expected values.** A DAX check query returned identical values before and after a refresh from a second copy of the data. The values matched the expected values (UAT-01, UAT-14).
- **Rejected rows are not in any KPI.** The rejected-rows count is shown separately on the Executive overview.
- **Role totals add back to company totals.** The automated checks confirm that the channel and warehouse scopes add up to the company totals (see [security-validation.md](security-validation.md)).
- **Refresh test.** Changing only the data folder parameter, to a copy of the data, gave identical results (UAT-14).

## Limits

- The checks use the same synthetic files as the report. They do not test against a live source system.
- The Power BI Service was not tested.
