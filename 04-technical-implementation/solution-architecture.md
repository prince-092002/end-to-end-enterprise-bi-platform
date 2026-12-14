# Solution architecture

The solution turns sales, expense, budget and inventory data into one set of KPIs. The data is fictional and synthetic. Raw CSV files are cleaned in SQL, loaded into a star schema in a single SQLite file, and exported to CSV. Power BI loads those CSV files through Power Query, then applies DAX measures and row-level security (RLS). Four report pages sit on top of the model.

## 1. Architecture flow

```mermaid
flowchart LR
    A["Synthetic raw data<br/>9 CSV files, generated with Python<br/>data/raw/"] --> B["Raw load<br/>CSV read as text into raw_* tables<br/>src/build_db.py"]
    B --> C["SQL staging and validation<br/>sql/01_staging.sql"]
    C --> D["Star schema<br/>sql/02_star.sql"]
    D --> E["KPI views<br/>sql/03_kpis.sql"]
    D --> F["CSV export<br/>powerbi/export_tables.py"]
    F --> G["Power Query (M)<br/>powerbi/power_query.m"]
    G --> H["Power BI model<br/>relationships, hierarchies, hidden keys"]
    H --> I["DAX measures and RLS<br/>powerbi/measures.dax<br/>powerbi/display_measures.tmdl<br/>powerbi/rls_roles.dax"]
    I --> J["Report pages 1 to 4<br/>Executive overview, Sales and margin,<br/>Expense vs budget, Inventory health"]
```

## 2. Layers

| Layer | Purpose in plain terms | Files |
|---|---|---|
| Synthetic raw data | Fictional source files for sales lines, general-ledger expenses, budgets, month-end stock, products, accounts, cost centres, customers and user access. | `data/raw/*.csv` (9 files) |
| Raw load | Copies each CSV into a table without changing it. Each row gets its line number (`src_row`), so rejected rows can be traced back to the source. | `src/build_db.py` |
| Staging and validation | Cleans the text, removes rows that break the rules, and records each removed row with a reason. | `sql/01_staging.sql` |
| Star schema | Splits the cleaned data into fact tables (measurements) and dimension tables (descriptions), joined by integer keys. | `sql/02_star.sql`, output `data/bi.db` |
| KPI views | Calculates each headline KPI for four periods, so the numbers can be compared with the report. | `sql/03_kpis.sql` |
| CSV export | Writes the star schema to 13 CSV files for Power BI. It also writes the expected values for each report card. | `powerbi/export_tables.py`, `powerbi/data/`, `powerbi/expected_values.md` |
| Power Query | Reads each CSV, sets column types and removes blanks. Each table is one query. | `powerbi/power_query.m` |
| Power BI model | Holds the 13 tables, 14 relationships, the date table, hierarchies and hidden key columns. | `powerbi/quillfern_bi.pbix` |
| DAX measures | Defines the KPI formulas and the display-only measures used for labels, insight sentences and colours. | `powerbi/measures.dax`, `powerbi/display_measures.tmdl` |
| Row-level security | Limits each user to their own channel, warehouse or the full company. | `powerbi/rls_roles.dax` |
| Report pages | Four pages with KPI cards, charts and a data-quality table. | Layout in [reproduction-guide.md](reproduction-guide.md) |

## 3. Star schema

### 3.1 Tables

| Table | Type | Grain (one row is) | Key | Other columns |
|---|---|---|---|---|
| `fact_sales` | Fact | One cleaned sales order line | `date_key`, `product_key`, `channel_key`, `warehouse_key`, `customer_key` | `order_id` (text, not a key), `line_no`, `quantity`, `unit_price`, `discount_rate`, `net_revenue`, `cogs`, `is_return` |
| `fact_expense` | Fact | One general-ledger expense line | `date_key`, `account_key`, `cost_center_key` | `gl_id`, `amount` |
| `fact_budget` | Fact | One month, account and cost centre | `date_key` (first day of the month), `account_key`, `cost_center_key` | `budget_amount` |
| `fact_inventory` | Fact | One month-end, SKU and warehouse | `date_key` (month-end date), `product_key`, `warehouse_key` | `units_on_hand`, `inventory_value` |
| `dim_date` | Dimension | One calendar day, 1 Jan 2024 to 31 Dec 2025 | `date_key` (yyyymmdd integer) | `date`, `year`, `quarter`, `month_number`, `month_name`, `year_month`, `days_in_month`, `month_end_flag` |
| `dim_product` | Dimension | One SKU | `product_key` | `sku`, `product_name`, `category`, `unit_cost`, `active_flag` |
| `dim_channel` | Dimension | One sales channel (Online, Wholesale, Marketplace) | `channel_key` | `channel_name` |
| `dim_warehouse` | Dimension | One warehouse (East, West) | `warehouse_key` | `warehouse_name` |
| `dim_account` | Dimension | One ledger account | `account_key` | `account_code`, `account_name`, `account_group` |
| `dim_cost_center` | Dimension | One cost centre | `cost_center_key` | `cost_center_name`, `cost_center_type` (Channel, Warehouse or Corporate), `linked_channel_key`, `linked_warehouse_key` |
| `dim_customer` | Dimension | One customer | `customer_key` | `customer_id`, `segment` |

Outside the star, two tables support the model:

- `security_user_access` maps each user to a role (Channel, Warehouse or Full) and to a channel or warehouse key. The RLS rules read it directly. It has no relationship.
- `rejected_rows` holds one row per rejected source row: `source_table`, `source_row_id` and `reason`. It has no relationship.

### 3.2 Relationships

The model has 14 relationships. Each one runs from a fact table (many side) to a dimension (one side), with single-direction filtering.

`dim_cost_center` is not linked to `dim_channel` or `dim_warehouse`. Its two link columns (`linked_channel_key`, `linked_warehouse_key`) are plain attributes. This avoids two filter paths between the same tables.

### 3.3 Entity diagram

The diagram shows the star tables and their keys. Column types are the storage types the SQL produces (integer, real or text). `security_user_access` and `rejected_rows` are left out because they are not part of the star.

```mermaid
erDiagram
    dim_date ||--o{ fact_sales : "date_key"
    dim_product ||--o{ fact_sales : "product_key"
    dim_channel ||--o{ fact_sales : "channel_key"
    dim_warehouse ||--o{ fact_sales : "warehouse_key"
    dim_customer ||--o{ fact_sales : "customer_key"
    dim_date ||--o{ fact_expense : "date_key"
    dim_account ||--o{ fact_expense : "account_key"
    dim_cost_center ||--o{ fact_expense : "cost_center_key"
    dim_date ||--o{ fact_budget : "date_key"
    dim_account ||--o{ fact_budget : "account_key"
    dim_cost_center ||--o{ fact_budget : "cost_center_key"
    dim_date ||--o{ fact_inventory : "date_key"
    dim_product ||--o{ fact_inventory : "product_key"
    dim_warehouse ||--o{ fact_inventory : "warehouse_key"

    dim_date {
        integer date_key PK
        text date
        integer year
        integer quarter
        integer month_number
        text month_name
        text year_month
        integer days_in_month
        integer month_end_flag
    }
    dim_product {
        integer product_key PK
        text sku
        text product_name
        text category
        real unit_cost
        integer active_flag
    }
    dim_channel {
        integer channel_key PK
        text channel_name
    }
    dim_warehouse {
        integer warehouse_key PK
        text warehouse_name
    }
    dim_account {
        integer account_key PK
        integer account_code
        text account_name
        text account_group
    }
    dim_cost_center {
        integer cost_center_key PK
        text cost_center_name
        text cost_center_type
        integer linked_channel_key
        integer linked_warehouse_key
    }
    dim_customer {
        integer customer_key PK
        text customer_id
        text segment
    }
    fact_sales {
        integer date_key FK
        integer product_key FK
        integer channel_key FK
        integer warehouse_key FK
        integer customer_key FK
        text order_id
        integer line_no
        integer quantity
        real unit_price
        real discount_rate
        real net_revenue
        real cogs
        integer is_return
    }
    fact_expense {
        text gl_id
        integer date_key FK
        integer account_key FK
        integer cost_center_key FK
        real amount
    }
    fact_budget {
        integer date_key FK
        integer account_key FK
        integer cost_center_key FK
        real budget_amount
    }
    fact_inventory {
        integer date_key FK
        integer product_key FK
        integer warehouse_key FK
        integer units_on_hand
        real inventory_value
    }
```

### 3.4 Key rules

- `date_key` is an integer in yyyymmdd form, for example 20240101.
- A budget row uses the first day of its month. A stock row uses the last day of its month.
- Stock rows exist only at month-ends.
- `is_return` is stored as 1 for a negative-quantity line and 0 otherwise.
- The keys are integer surrogates built with `ROW_NUMBER()`, except `channel_key` and `warehouse_key`, which are fixed numbers set in `sql/02_star.sql`.

## 4. Data transformation rules

The cleaning rules are in [sql/01_staging.sql](sql/01_staging.sql). The load step only copies the raw files. All cleaning happens in SQL.

| Rule | What the SQL does | Result |
|---|---|---|
| SKU format | Trims spaces and upper-cases every SKU. The generator plants 1,500 sales lines with case or space variants of valid SKUs. | Fixed, not rejected |
| Channel and warehouse text | Trims spaces. | Fixed |
| Duplicates | A line that is identical to an earlier line in every field is a duplicate. The first copy is kept. | 120 rows rejected as `duplicate` |
| Empty channel | A line with a blank channel is rejected. | 90 rows rejected as `empty channel` |
| Unknown SKU | A line whose SKU is not in the product list is rejected. | 60 rows rejected as `unknown SKU` |
| Priority | Each rejected row gets one reason. Duplicate wins over empty channel, and empty channel wins over unknown SKU. | Every rejected row is counted once |
| Returns | Lines with negative quantity are kept. They are counted on their own date. | Not rejected |

Every rejected row is written to `rejected_rows` with its source table, its line number and its reason. The total is 270 rows (120 + 90 + 60). The check script asserts that the three counts equal the counts the generator planted.

`net_revenue` is quantity × unit price × (1 − discount), rounded to 4 decimals. `cogs` is quantity × product unit cost, rounded to 4 decimals. The rounding only removes floating-point noise, because prices and discounts have 2 decimals.

## 5. KPI layer

### 5.1 SQL views

[sql/03_kpis.sql](sql/03_kpis.sql) defines four periods: All (Jan 2024 to Dec 2025), 2024, 2025 and 2025-01. It then defines one view for each headline KPI, named `v_kpi_*`. A monthly view, `v_kpi_monthly`, feeds the line charts and the checks.

A ratio is NULL when its denominator is zero (`NULLIF`). Revenue YoY % is NULL when the same span one year earlier is outside the data. The periods 2024 and All therefore have no prior-year value.

### 5.2 Model measures

[powerbi/measures.dax](powerbi/measures.dax) defines the 21 model measures. Each one is a KPI, a supporting measure or a data-quality count. Divisions use `DIVIDE`, so a zero or blank denominator returns blank.

| Folder | Measures |
|---|---|
| Sales (10) | Net Revenue, Gross Units Sold, Returned Units, Return Rate %, Orders, Average Order Value, COGS, Gross Margin %, Net Revenue Prior Year, Revenue YoY % |
| Expense (4) | Operating Expense, Budget Expense, Expense Variance %, Operating Margin % |
| Inventory (6) | Inventory Value, Average Inventory, Months in Filter, Days in Filter, Inventory Turns (annualised), Days of Inventory on Hand |
| Data quality (1) | Rejected Rows |

The 12 headline KPIs are the ones with a `v_kpi_*` view in `sql/03_kpis.sql`. The SQL and DAX use different functions for the same ratios (`NULLIF` in SQL, `DIVIDE` in DAX). Both return blank for a zero denominator.

### 5.3 Display-only measures

The 25 display-only measures feed the dashboard only. They are in the `Folder: Display` group of [powerbi/measures.dax](powerbi/measures.dax). The same 25 are loaded from [powerbi/display_measures.tmdl](powerbi/display_measures.tmdl). They drive the "2025: x" reference labels, the insight sentences, the whole-period year-on-year tile and the colour rules. They change no KPI. Each KPI keeps its own formula, and no KPI uses these measures.

| Group | Measures |
|---|---|
| Year and year-on-year | Latest Year, Revenue YoY Display |
| Reference labels | Net Revenue Latest, Gross Units Latest, Average Order Value Latest, Return Rate Latest, Gross Margin Latest, Operating Margin Latest, Operating Expense Latest, Budget Expense Latest, Expense Variance Latest, Inventory Turns Latest, Days of Inventory Latest |
| Text | Expense vs Budget Text, Budget Status Word |
| Insight sentences | Insight Overview, Insight Sales, Insight Expense, Insight Inventory |
| Colours | Variance Colour, Return Rate Colour, Gross Margin Colour, Gross Margin All Products, Category Colour, Gross Margin Bar Colour |

Notes on the display measures:

- `Latest Year` is the last year in `dim_date`. It is never a typed year.
- `Revenue YoY Display` shows the latest year against the year before when no single year is selected. At the whole period it shows 15.1%. The KPI `Revenue YoY %` stays blank at the whole period.
- The date-range slicer is not supported. The measures assume the Year and Month dropdown slicers.

### 5.4 Checks against the KPIs

The automated checks in [check.py](check.py) recompute each headline KPI independently from the raw files. They compare the result with the SQL views for four periods. They also check that kept rows plus rejected rows equal the raw row count. The checks do not run DAX. The DAX values are checked separately by running DAX queries in Power BI Desktop and comparing them with [powerbi/expected_values.md](powerbi/expected_values.md).

[powerbi/verify_export.py](powerbi/verify_export.py) checks the exported CSV files against the database, and recomputes the measures independently from those files. It also checks that every column named in the Power Query file and the DAX files exists.

## 6. Row-level security

[powerbi/rls_roles.dax](powerbi/rls_roles.dax) holds the three roles. The design is:

- Filters sit on the dimension tables. They read `security_user_access` through a lookup on the signed-in name (`USERPRINCIPALNAME()`). The security table needs no relationship, and the model does not use bidirectional filtering.
- Channel Manager sees its own channel's sales, its own channel cost centre's expense and budget, and all warehouses. A mapped Channel Manager therefore sees company-wide stock.
- Warehouse Manager sees sales shipped from its own warehouse, its own warehouse stock, and its own warehouse cost centre's expense and budget.
- Full Access has no filter. It sees all rows, including the Corporate cost centre and `rejected_rows`.
- The two manager roles filter `rejected_rows` with `FALSE()`. Only Full Access sees data-quality detail.
- A user who is not in `security_user_access` sees nothing under either manager role.

| Role | Tables filtered | Sees |
|---|---|---|
| Channel Manager | `dim_channel`, `dim_cost_center`, `dim_warehouse`, `rejected_rows` | Own channel sales and cost centre. All warehouses and stock. No rejected rows. |
| Warehouse Manager | `dim_warehouse`, `dim_cost_center`, `rejected_rows` | Own warehouse sales, stock and cost centre. No rejected rows. |
| Full Access | None | Everything. |

The test users are fictional and use the domain quillfern.example. The expected figures for each test user are in [powerbi/expected_values.md](powerbi/expected_values.md). The automated unit tests for the RLS logic are in `tests/test_rls.py`. The security validation record is at [../03-validation/security-validation.md](../03-validation/security-validation.md).

Limit: Channel Manager sees own-channel cost of sales with company-wide stock. Inventory Turns and Days of Inventory on Hand therefore mix two scopes for that role. The Page 4 footnote says that Channel Managers see company-wide stock. The two cards are meant for Warehouse Managers and Full Access.

## 7. Theme

The theme is "Quillfern Home Dark", in [powerbi/theme.json](powerbi/theme.json).

| Element | Value |
|---|---|
| Page and visual background | #0B0A12 |
| Panel background | #14121F |
| Border | #2A2740 |
| Text | #F2F0FA |
| Secondary text | #B4B0CC |
| Accent (first colour, focal tile border) | #A78BFA |
| Chart colour sequence | #A78BFA, #5A91D0, #2FA58C, #B8609A, #CC744A, #8A86A3, #C4B5FD, #FBBF24, #34D399, #F87171 |

Some visuals override these colours. The overrides are set in Power BI Desktop, not in the theme file. The category colours are fixed in the `Category Colour` measure.

## 8. Stack

| Layer | Technology | Used for |
|---|---|---|
| Database | SQLite | One file, `data/bi.db`, holds the raw tables, staging tables, the star schema and the KPI views |
| Transformation | SQL | Staging, validation, star schema and KPI views (`sql/`) |
| Data loading | Power Query (M) | Reads the 13 CSV files and sets column types (`powerbi/power_query.m`) |
| Calculations | DAX | Model measures, display-only measures and RLS filters (`powerbi/*.dax`, `powerbi/display_measures.tmdl`) |
| Report | Power BI Desktop | Data model, report pages and View as testing |
| Access control | Row-level security | Role filters on the dimension tables |

Python is used only to generate the synthetic raw data (`src/generate.py`).

## 9. Model view

The model view shows all tables and relationships.

![Model view in Power BI Desktop](../02-dashboard-showcase/screenshots/model_view.png)

## 10. Technical constraints

- The data is fictional and synthetic. It covers Jan 2024 to Dec 2025, in USD, with no tax or shipping.
- Power BI reads the CSV files from a folder set in the `FolderPath` parameter. It is not a live database connection. Changing the folder means changing that one parameter.
- The Power BI Desktop version used is not recorded in the project. The current release was used for the build.
- Power BI Service has not been tested. This covers publishing, scheduled refresh, and RLS role membership in the Service.
- The automated checks recompute the figures independently. They do not execute DAX.
- Three display measures (`Gross Margin All Products`, `Category Colour`, `Gross Margin Bar Colour`) have not been checked with a DAX query.
- The divide-by-zero rule (blank when the denominator is zero) has not been tested.
- A blank `Rejected Rows` result for the manager roles depends on how `COUNTROWS` returns an empty table. The expected result is blank. A card showing 0 would be a finding.
- Stock is available only at month-ends. Inventory Value uses the last month in the filter. Average Inventory averages the monthly totals.
- Month axis labels on the line charts rotate when they do not fit. This is expected.
