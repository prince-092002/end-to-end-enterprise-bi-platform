-- Star schema per 04-technical-implementation/solution-architecture.md. Keys are integer surrogates; date_key is yyyymmdd.

CREATE TABLE dim_date AS
WITH RECURSIVE d(dt) AS (SELECT '2024-01-01' UNION ALL SELECT date(dt, '+1 day') FROM d WHERE dt < '2025-12-31')
SELECT CAST(strftime('%Y%m%d', dt) AS INTEGER) AS date_key, dt AS date,
       CAST(strftime('%Y', dt) AS INTEGER) AS year, (CAST(strftime('%m', dt) AS INTEGER) + 2) / 3 AS quarter,
       CAST(strftime('%m', dt) AS INTEGER) AS month_number,
       substr('JanFebMarAprMayJunJulAugSepOctNovDec', (CAST(strftime('%m', dt) AS INTEGER) - 1) * 3 + 1, 3) AS month_name,
       strftime('%Y-%m', dt) AS year_month,
       CAST(strftime('%d', date(dt, 'start of month', '+1 month', '-1 day')) AS INTEGER) AS days_in_month,
       CASE WHEN dt = date(dt, 'start of month', '+1 month', '-1 day') THEN 1 ELSE 0 END AS month_end_flag
FROM d;

CREATE TABLE dim_product AS
SELECT ROW_NUMBER() OVER (ORDER BY sku) AS product_key, sku, product_name, category, unit_cost, active AS active_flag FROM stg_products;

CREATE TABLE dim_channel (channel_key INTEGER, channel_name TEXT);
INSERT INTO dim_channel VALUES (1, 'Online'), (2, 'Wholesale'), (3, 'Marketplace');

CREATE TABLE dim_warehouse (warehouse_key INTEGER, warehouse_name TEXT);
INSERT INTO dim_warehouse VALUES (1, 'East'), (2, 'West');

CREATE TABLE dim_account AS
SELECT ROW_NUMBER() OVER (ORDER BY account_code) AS account_key, CAST(account_code AS INTEGER) AS account_code, account_name, account_group
FROM raw_accounts;

CREATE TABLE dim_cost_center AS
SELECT ROW_NUMBER() OVER (ORDER BY c.src_row) AS cost_center_key, c.cost_center AS cost_center_name, c.cost_center_type,
       ch.channel_key AS linked_channel_key, w.warehouse_key AS linked_warehouse_key
FROM raw_cost_centers c
LEFT JOIN dim_channel ch ON ch.channel_name = c.linked_channel
LEFT JOIN dim_warehouse w ON w.warehouse_name = c.linked_warehouse;

CREATE TABLE dim_customer AS
SELECT ROW_NUMBER() OVER (ORDER BY customer_id) AS customer_key, customer_id, segment FROM raw_customers;

CREATE TABLE fact_sales AS
SELECT CAST(replace(s.order_date, '-', '') AS INTEGER) AS date_key, p.product_key, ch.channel_key, w.warehouse_key, cu.customer_key,
       s.order_id, s.line_no, s.quantity, s.unit_price, s.discount_rate,
       -- price and discount have 2 decimals, so 4 decimals is exact; rounding only removes float noise
       ROUND(s.quantity * s.unit_price * (1 - s.discount_rate), 4) AS net_revenue,
       ROUND(s.quantity * p.unit_cost, 4) AS cogs,
       CASE WHEN s.quantity < 0 THEN 1 ELSE 0 END AS is_return
FROM stg_sales s
JOIN dim_product p ON p.sku = s.sku
JOIN dim_channel ch ON ch.channel_name = s.channel
JOIN dim_warehouse w ON w.warehouse_name = s.warehouse
JOIN dim_customer cu ON cu.customer_id = s.customer_id;

CREATE TABLE fact_expense AS
SELECT g.gl_id, CAST(replace(g.posting_date, '-', '') AS INTEGER) AS date_key, a.account_key, c.cost_center_key, g.amount
FROM stg_gl g
JOIN dim_account a ON a.account_code = g.account_code
JOIN dim_cost_center c ON c.cost_center_name = g.cost_center;

CREATE TABLE fact_budget AS
SELECT CAST(replace(b.month, '-', '') AS INTEGER) AS date_key, a.account_key, c.cost_center_key, b.budget_amount
FROM stg_budget b
JOIN dim_account a ON a.account_code = b.account_code
JOIN dim_cost_center c ON c.cost_center_name = b.cost_center;

CREATE TABLE fact_inventory AS
SELECT CAST(replace(i.month_end_date, '-', '') AS INTEGER) AS date_key, p.product_key, w.warehouse_key,
       i.units_on_hand, ROUND(i.units_on_hand * p.unit_cost, 4) AS inventory_value
FROM stg_inventory i
JOIN dim_product p ON p.sku = i.sku
JOIN dim_warehouse w ON w.warehouse_name = i.warehouse;

CREATE TABLE security_user_access AS
SELECT u.user_upn, u.role, ch.channel_key, w.warehouse_key
FROM raw_user_access u
LEFT JOIN dim_channel ch ON ch.channel_name = u.channel
LEFT JOIN dim_warehouse w ON w.warehouse_name = u.warehouse;
