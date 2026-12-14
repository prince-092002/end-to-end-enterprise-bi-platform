-- Staging: clean the raw_* tables (loaded as text by build_db.py, with src_row = 1-based row in the CSV).
-- Rules (01-business-analysis/business-requirements.md, business rules section): trim and upper-case SKUs; reject duplicates, empty channel, unknown SKU; keep returns.

CREATE TABLE stg_products AS
SELECT upper(trim(sku)) AS sku, product_name, category, CAST(unit_cost AS REAL) AS unit_cost,
       CAST(list_price AS REAL) AS list_price, CAST(active AS INTEGER) AS active
FROM raw_products;

CREATE TABLE stg_sales_all AS
SELECT src_row, order_id, CAST(line_no AS INTEGER) AS line_no, order_date, upper(trim(sku)) AS sku,
       CAST(quantity AS INTEGER) AS quantity, CAST(unit_price AS REAL) AS unit_price,
       CAST(discount_rate AS REAL) AS discount_rate, trim(channel) AS channel, trim(warehouse) AS warehouse, customer_id,
       -- rn > 1 marks the second and later copies of an identical line; the first copy stays
       ROW_NUMBER() OVER (PARTITION BY order_id, line_no, order_date, upper(trim(sku)), quantity, unit_price,
                                       discount_rate, trim(channel), trim(warehouse), customer_id ORDER BY src_row) AS rn
FROM raw_sales_order_lines;

-- One reason per rejected row; duplicate wins over the other two so every row is counted once.
CREATE TABLE rejected_rows AS
SELECT 'sales_order_lines' AS source_table, src_row AS source_row_id,
       CASE WHEN rn > 1 THEN 'duplicate' WHEN channel = '' THEN 'empty channel' ELSE 'unknown SKU' END AS reason
FROM stg_sales_all s
WHERE rn > 1 OR channel = '' OR NOT EXISTS (SELECT 1 FROM stg_products p WHERE p.sku = s.sku);

CREATE TABLE stg_sales AS
SELECT * FROM stg_sales_all s
WHERE src_row NOT IN (SELECT source_row_id FROM rejected_rows);

CREATE TABLE stg_gl AS
SELECT gl_id, posting_date, CAST(account_code AS INTEGER) AS account_code, cost_center, CAST(amount AS REAL) AS amount FROM raw_gl_expenses;

CREATE TABLE stg_budget AS
SELECT month, CAST(account_code AS INTEGER) AS account_code, cost_center, CAST(budget_amount AS REAL) AS budget_amount FROM raw_budget;

CREATE TABLE stg_inventory AS
SELECT month_end_date, upper(trim(sku)) AS sku, trim(warehouse) AS warehouse, CAST(units_on_hand AS INTEGER) AS units_on_hand
FROM raw_inventory_month_end;
