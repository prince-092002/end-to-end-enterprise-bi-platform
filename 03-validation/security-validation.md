# Security validation

The report limits which rows each user sees. This document sets out the three security roles, the test users for each role, and what was tested. Row-level security controls rows only. It does not hide pages. All test users are fictional and use the domain quillfern.example.

## Roles in business terms

| Role | Visible | Not visible |
|---|---|---|
| Channel Manager | Sales for their own channel only (Online, Wholesale or Marketplace). Expense and budget for their own channel's cost centre only. Company-wide stock. | Other channels' sales and cost centres. The Corporate cost centre. Rejected-row detail. |
| Warehouse Manager | Sales shipped from their own warehouse (East or West). Stock in their own warehouse. Expense and budget for their own warehouse's cost centre only. | The other warehouse's sales and stock. The Corporate cost centre. Rejected-row detail. |
| Full Access | All rows, including the Corporate cost centre and rejected-row detail. | Nothing. The role has no filter, so it has no deny test by design (assumption A-12). |
| No mapping | No sales, stock, expense or budget. | Everything. A user who is in no role gets no rows under either manager role. |

The Finance Controller, the Executive and the Analyst share the Full Access role (decision D-04).

Channel Managers see company-wide stock because stock is shared across channels (assumption A-04). That creates a limit, described below.

## Screenshots

![Channel Manager view: the Sales and margin page shows Online data only, with the banner "Now viewing as: Channel Manager, channel.online@quillfern.example"](../02-dashboard-showcase/screenshots/view_as_channel_manager.png)

Caption: The Sales and margin page as seen by channel.online. Net revenue is $1.98M, and the revenue and margin charts show Online only.

![Warehouse Manager view: the Inventory health page shows East only, with the banner "Now viewing as: Warehouse Manager, warehouse.east@quillfern.example"](../02-dashboard-showcase/screenshots/view_as_warehouse_manager.png)

Caption: The Inventory health page as seen by warehouse.east. Stock value is $363,169, and the warehouse chart shows East only.

![Full Access view: the Executive overview page with the banner "Now viewing as: Full Access, finance.controller@quillfern.example"](../02-dashboard-showcase/screenshots/view_as_full_access.png)

Caption: The Executive overview as seen by finance.controller. Net revenue is $9.15M, and the rejected-rows panel shows 270.

![Manage security roles dialog in Power BI Desktop, with the Channel Manager rule on the channel dimension](../02-dashboard-showcase/screenshots/manage_roles.png)

Caption: The role definitions in Power BI Desktop. The Channel Manager rule on the channel dimension keeps only the channel that the signed-in account is mapped to in the `security_user_access` table.

## Test-user matrix

"Expected" values are from the [expected values file](../04-technical-implementation/powerbi/expected_values.md). "Recorded" values are from [uat-results.md](uat-results.md).

| Test user | Role | Scenario | Run in the 2026-12-12 main run? | Expected (whole period) | Recorded result | Status |
|---|---|---|---|---|---|---|
| channel.online@quillfern.example | Channel Manager | UAT-05, UAT-06 | Yes | Net revenue $1,977,713; 31,967 units; expense $321,423 vs budget $299,100; stock $710,525 (company-wide); rejected rows blank | As expected. Only the Online cost centre shows. Corporate excluded. | Pass |
| channel.wholesale@quillfern.example | Channel Manager | Deny test (UAT-06) | No. Checked on 2026-12-11 only. | Net revenue $5,454,802; 102,456 units; expense $396,059 vs budget $411,080; stock $710,525 | Matched on 2026-12-11 (2026-12-11 run) | Not run on 2026-12-12 |
| channel.marketplace@quillfern.example | Channel Manager | Deny test (UAT-06) | No. Checked on 2026-12-11 only. | Net revenue $1,716,468; 27,032 units; expense $309,929 vs budget $291,750; stock $710,525 | Matched on 2026-12-11 (2026-12-11 run) | Not run on 2026-12-12 |
| warehouse.east@quillfern.example | Warehouse Manager | UAT-07, UAT-08 | Yes | Net revenue $4,715,282; 83,407 units; expense $533,010 vs budget $520,360; stock $363,169 | Sales $4.72M, 83,407 units; expense $533.01K vs $520.36K; stock $363,169. West not shown. | Pass |
| warehouse.west@quillfern.example | Warehouse Manager | Deny test (UAT-08) | No. Checked on 2026-12-11 only. | Net revenue $4,433,700; 78,048 units; expense $479,724 vs budget $488,330; stock $347,356 | Matched on 2026-12-11 (2026-12-11 run) | Not run on 2026-12-12 |
| finance.controller@quillfern.example | Full Access | UAT-09 | Yes | Net revenue $9,148,983; 161,455 units; expense $2,798,708 vs budget $2,757,290; stock $710,525; rejected rows 270 | $9.15M; 15.1%; 44.0%; 13.4%; $2.80M vs $2.76M; rejected rows 270. Corporate visible. | Pass |
| executive@quillfern.example | Full Access | Not tested under View as | No | Same as Full Access totals | Not applicable | Not run under View as (UAT-09 note). Used in UAT-01 outside View as. |
| analyst@quillfern.example | Full Access | Not tested under View as | No | Same as Full Access totals | Not applicable | Not run under View as (UAT-09 note). Used in UAT-13 and UAT-14 outside View as. |
| unmapped.user@quillfern.example | No mapping | UAT-10 (under both manager roles) | Yes | Every value blank | Every value blank on all four pages, under both roles | Pass (after a defect fix on the same day; see UAT-10) |

Full Access has no deny test by design (assumption A-12). The Corporate cost centre is checked from the manager roles in UAT-06.

## Limitations

- **Test users not run.** executive@ and analyst@ were not run under View as. channel.wholesale, channel.marketplace and warehouse.west were not run in the 2026-12-12 main run. Their results come from the 2026-12-11 run.
- **Power BI Service not tested.** The roles were tested in Power BI Desktop only. In the Service, a user who is a workspace Member, Contributor or Admin bypasses row-level security. Report users need Viewer access or an app (assumption A-11). This has not been tested.
- **Channel Manager inventory limit.** A Channel Manager sees company-wide stock, but their cost of goods sold covers their own channel only. Inventory turns and days of inventory on hand therefore mix two scopes for that role. The inventory page footnote says Channel Managers see company-wide stock. Turns and days on hand are meant for Warehouse Managers and Full Access (see [solution-architecture.md](../04-technical-implementation/solution-architecture.md)).
- **Row-level security only.** Page-level access is not controlled by these roles (decision D-04).
