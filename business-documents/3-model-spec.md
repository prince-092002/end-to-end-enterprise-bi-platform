# Model spec

Status: Plan and Build complete; UAT run 2026-12-12; no stakeholder sign-off (fictional case). The exact DAX is in `powerbi/measures.dax` and `powerbi/rls_roles.dax`. This file gives names, formulas in words and the rules.

## 1. Fact tables

| Table | Grain (one row is) | Keys | Measures (stored columns) |
|---|---|---|---|
| fact_sales | One cleaned sales order line | date_key, product_key, channel_key, warehouse_key, customer_key. order_id is kept as text, not a key. | quantity, unit_price, discount_rate, net_revenue (quantity × unit price × (1 − discount)), cogs (quantity × unit cost), is_return (true when quantity is negative) |
| fact_expense | One general-ledger expense line | date_key, account_key, cost_center_key | amount |
| fact_budget | One month, account and cost centre | date_key (first day of the month), account_key, cost_center_key | budget_amount |
| fact_inventory | One month-end, SKU and warehouse | date_key (last day of the month), product_key, warehouse_key | units_on_hand, inventory_value (units on hand × unit cost) |

## 2. Dimension tables

| Table | Key | Attributes | Hierarchy |
|---|---|---|---|
| dim_date | date_key | date, year, quarter, month number, month name, year-month, days in month, month-end flag | Year > Quarter > Month > Date |
| dim_product | product_key | SKU, product name, category, unit cost, active flag | Category > SKU |
| dim_channel | channel_key | channel name (Online, Wholesale, Marketplace) | None |
| dim_warehouse | warehouse_key | warehouse name (East, West) | None |
| dim_account | account_key | account code, account name, account group | Account group > Account |
| dim_cost_center | cost_center_key | cost centre name, type (Channel, Warehouse, Corporate), linked_channel_key, linked_warehouse_key (both blank for Corporate) | Type > Name |
| dim_customer | customer_key | customer ID, segment | None. Not used on any page in this version. |

Reference tables (not part of the star):

| Table | Purpose | Columns |
|---|---|---|
| security_user_access | Row-level security mapping | user_upn; role ("Channel", "Warehouse" or "Full"); channel_key (filled for Channel rows, blank otherwise); warehouse_key (filled for Warehouse rows, blank otherwise) |
| rejected_rows | Data-quality table. One row per rejected source row. | source table, source row ID, reason. No count column: Rejected Rows = row count. RLS: the Channel Manager and Warehouse Manager roles filter this table with FALSE(), so only Full Access sees data-quality detail (Analyst and Finance own data quality). |

The sales-line grain holds for every row. Every row in fact_sales has exactly one channel and one warehouse.

## 3. Relationships

All relationships are many-to-one (many fact rows to one dimension row). Filters flow from the dimension to the fact (single direction).

| From (many side) | To (one side) | Cardinality | Filter direction | Note |
|---|---|---|---|---|
| fact_sales.date_key | dim_date.date_key | Many to one | Single | |
| fact_sales.product_key | dim_product.product_key | Many to one | Single | |
| fact_sales.channel_key | dim_channel.channel_key | Many to one | Single | |
| fact_sales.warehouse_key | dim_warehouse.warehouse_key | Many to one | Single | |
| fact_sales.customer_key | dim_customer.customer_key | Many to one | Single | |
| fact_expense.date_key | dim_date.date_key | Many to one | Single | |
| fact_expense.account_key | dim_account.account_key | Many to one | Single | |
| fact_expense.cost_center_key | dim_cost_center.cost_center_key | Many to one | Single | |
| fact_budget (same three keys) | dim_date, dim_account, dim_cost_center | Many to one | Single | Budget uses the first day of the month |
| fact_inventory.date_key | dim_date.date_key | Many to one | Single | Inventory uses the last day of the month |
| fact_inventory.product_key | dim_product.product_key | Many to one | Single | |
| fact_inventory.warehouse_key | dim_warehouse.warehouse_key | Many to one | Single | |

Not related on purpose:
- dim_cost_center is not linked to dim_channel or dim_warehouse. The link is an attribute (linked_channel_key, linked_warehouse_key). This avoids two paths between the same tables.
- security_user_access has no relationship. It is read only by the RLS rules.

## 4. DAX measures

Names and meanings only. The exact DAX comes in Build. Each measure is checked against its Python hand calculation (AC-03).

| Measure | Purpose | Formula in words |
|---|---|---|
| Net Revenue | Money from sales after discounts and returns | Sum of net_revenue |
| Gross Units Sold | Units sold, before returns | Sum of quantity where quantity is positive |
| Returned Units | Units sent back | Absolute sum of quantity where quantity is negative |
| Return Rate % | Share of units sent back | Returned Units ÷ Gross Units Sold |
| Orders | Distinct orders | Count of distinct order IDs that have at least one positive line |
| Average Order Value | Average net revenue per order | Net Revenue ÷ Orders |
| COGS | Product cost of sales | Sum of cogs |
| Gross Margin % | Share left after product cost | (Net Revenue − COGS) ÷ Net Revenue |
| Net Revenue Prior Year | Net revenue for the same months last year | Net Revenue shifted back one year on the date table |
| Revenue YoY % | Growth against the same months last year | (Net Revenue − Net Revenue Prior Year) ÷ Net Revenue Prior Year. Blank if no prior year. |
| Operating Expense | Total expense | Sum of amount in fact_expense |
| Budget Expense | Expense budget | Sum of budget_amount |
| Expense Variance % | Over or under budget | (Operating Expense − Budget Expense) ÷ Budget Expense |
| Operating Margin % | Share left after product cost and expense | (Net Revenue − COGS − Operating Expense) ÷ Net Revenue |
| Inventory Value | Stock value at the end of the last month in the filter | inventory_value at the last month in the filter |
| Average Inventory | Mean stock value over the filter | For each month-end in the filter, sum inventory_value. Then average those monthly totals across the months in the filter. |
| Months in Filter | Number of months used by the averages | Count of distinct year-month values in dim_date that stay in the filter |
| Days in Filter | Number of days used by the days-on-hand measure | Count of dim_date rows that stay in the filter |
| Inventory Turns (annualised) | Sell-through per year | COGS ÷ Average Inventory × 12 ÷ Months in Filter |
| Days of Inventory on Hand | Days of sales covered | Average Inventory ÷ (COGS ÷ Days in Filter) |
| Rejected Rows | Count of rows removed in cleaning | Count of rows in rejected_rows |

Divide-by-zero rule: a ratio shows blank when the denominator is zero (assumption, see the KPI dictionary).

## 5. Row-level security (RLS) roles

RLS controls rows, not pages. Finance and Executive share one role. Every role is dynamic where it is marked, using USERPRINCIPALNAME() and security_user_access.

| Role | Table | Filter | Effect |
|---|---|---|---|
| Channel Manager (dynamic) | dim_channel | [channel_key] IN CALCULATETABLE(VALUES(security_user_access[channel_key]), security_user_access[user_upn] = USERPRINCIPALNAME(), security_user_access[role] = "Channel") | Sales of own channel only |
| | dim_cost_center | type = Channel AND [linked_channel_key] IN the same set as the dim_channel filter | Expense and budget of own channel cost centre only |
| | dim_warehouse | NOT ISEMPTY(FILTER(security_user_access, security_user_access[user_upn] = USERPRINCIPALNAME() && security_user_access[role] = "Channel")) | A mapped Channel Manager sees all warehouses, so all stock is unchanged. An unmapped user gets no sales, inventory, expense or budget. |
| | fact_inventory | No filter (reached through dim_warehouse above) | Company-wide stock is visible to a mapped Channel Manager, because stock is shared across channels. See the limit below on turns and days on hand. |
| Warehouse Manager (dynamic) | dim_warehouse | [warehouse_key] IN CALCULATETABLE(VALUES(security_user_access[warehouse_key]), security_user_access[user_upn] = USERPRINCIPALNAME(), security_user_access[role] = "Warehouse") | Sales shipped from own warehouse, and own warehouse inventory. An unmapped user gets no rows. |
| | dim_cost_center | type = Warehouse AND [linked_warehouse_key] IN the same set as the dim_warehouse filter (role = "Warehouse") | Expense and budget of own warehouse cost centre only |
| Full Access | None | No filter | All rows, including Corporate cost centre |
| No mapping | None | User is in no role. Both role filters then return no keys. | No sales, inventory, expense or budget under either role. Tested in UAT-10 (View as with the Channel Manager role, then the Warehouse Manager role, each with an unmapped Other user). Service caveat: see assumption A-11 in the business spec. |

Corporate costs are visible only to Full Access. The Channel and Warehouse filters exclude the Corporate cost centre.

The role filters are DAX filters on the dimension tables themselves, written on keys with the role condition in the lookup (for example on dim_channel: [channel_key] IN CALCULATETABLE(VALUES(security_user_access[channel_key]), security_user_access[user_upn] = USERPRINCIPALNAME(), security_user_access[role] = "Channel")), so security_user_access needs no relationship and no bidirectional filtering.

Limit: a Channel Manager sees own-channel COGS (through sales) but company-wide inventory. Inventory Turns and Days of Inventory on Hand therefore mix two scopes for that role. The inventory visuals use neutral titles. The Page 4 footnote says Channel Managers see company-wide stock. Turns and days on hand are meant for Warehouse Managers and Full Access, not Channel Managers.

## 6. Test users and matrix

All test users are fake. They use the fictional domain quillfern.example. No real address is used.

Channel Manager and Warehouse Manager each have one positive test (the user sees their scope) and one deny test (the user does not see what is outside their scope). The no-mapping user has one deny test. Full Access has no deny test by design, because the role is unrestricted (assumption A-12). The Corporate-visibility gate is tested in UAT-06.

| Test user | Role | Scope | Sales | Expense and budget | Inventory | Corporate cost | Deny test |
|---|---|---|---|---|---|---|---|
| channel.online@quillfern.example | Channel Manager | Online | Online only | Online cost centre only | All | No | No Wholesale or Marketplace sales; no Corporate cost |
| channel.wholesale@quillfern.example | Channel Manager | Wholesale | Wholesale only | Wholesale cost centre only | All | No | No Online or Marketplace sales; no Corporate cost |
| channel.marketplace@quillfern.example | Channel Manager | Marketplace | Marketplace only | Marketplace cost centre only | All | No | No Online or Wholesale sales; no Corporate cost |
| warehouse.east@quillfern.example | Warehouse Manager | East | Shipped from East only | East cost centre only | East only | No | No West sales or West inventory |
| warehouse.west@quillfern.example | Warehouse Manager | West | Shipped from West only | West cost centre only | West only | No | No East sales or East inventory |
| finance.controller@quillfern.example | Full Access | All | All | All | All | Yes | None by design. Corporate gate tested in UAT-06. |
| executive@quillfern.example | Full Access | All | All | All | All | Yes | None by design. Corporate gate tested in UAT-06. |
| analyst@quillfern.example | Full Access | All | All | All | All | Yes | None by design. Corporate gate tested in UAT-06. |
| unmapped.user@quillfern.example | None (no mapping) | None | None | None | None | None | Sees no sales, inventory, expense or budget under the Channel Manager or Warehouse Manager role (UAT-10). |

Expected values for each test user are in `powerbi/expected_values.md` (Build). They are not repeated here.

Next: [4. Dashboard requirements](4-dashboard-requirements.md). Previous: [2. KPI dictionary](2-kpi-dictionary.md).
