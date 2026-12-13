-- KPI views (business-documents/2-kpi-dictionary.md). period = All (Jan 2024 - Dec 2025), 2024, 2025 or 2025-01 (Year 2025 + Month Jan).
-- A ratio is NULL when its denominator is 0 (NULLIF). Revenue YoY % is NULL unless the same span one year earlier is in the data.

-- py0..py1 is the same span one year earlier; NULL when it would start before the data
CREATE VIEW v_period AS
SELECT 'All' AS period, 20240101 AS d0, 20251231 AS d1, NULL AS py0, NULL AS py1 UNION ALL
SELECT '2024', 20240101, 20241231, NULL, NULL UNION ALL
SELECT '2025', 20250101, 20251231, 20240101, 20241231 UNION ALL
SELECT '2025-01', 20250101, 20250131, 20240101, 20240131;

CREATE VIEW v_base AS
SELECT p.period,
  (SELECT SUM(net_revenue) FROM fact_sales WHERE date_key BETWEEN p.d0 AND p.d1) AS net_revenue,
  (SELECT SUM(CASE WHEN quantity > 0 THEN quantity END) FROM fact_sales WHERE date_key BETWEEN p.d0 AND p.d1) AS gross_units,
  (SELECT -SUM(CASE WHEN quantity < 0 THEN quantity END) FROM fact_sales WHERE date_key BETWEEN p.d0 AND p.d1) AS returned_units,
  (SELECT COUNT(DISTINCT CASE WHEN quantity > 0 THEN order_id END) FROM fact_sales WHERE date_key BETWEEN p.d0 AND p.d1) AS orders,
  (SELECT SUM(cogs) FROM fact_sales WHERE date_key BETWEEN p.d0 AND p.d1) AS cogs,
  (SELECT SUM(amount) FROM fact_expense WHERE date_key BETWEEN p.d0 AND p.d1) AS expense,
  (SELECT SUM(budget_amount) FROM fact_budget WHERE date_key BETWEEN p.d0 AND p.d1) AS budget,
  -- stock rows exist only at month ends: average the monthly company totals
  (SELECT AVG(t) FROM (SELECT SUM(inventory_value) AS t FROM fact_inventory WHERE date_key BETWEEN p.d0 AND p.d1 GROUP BY date_key)) AS avg_inventory,
  (SELECT SUM(inventory_value) FROM fact_inventory WHERE date_key = (SELECT MAX(date_key) FROM fact_inventory WHERE date_key BETWEEN p.d0 AND p.d1)) AS inventory_value,
  (SELECT COUNT(DISTINCT year_month) FROM dim_date WHERE date_key BETWEEN p.d0 AND p.d1) AS months,
  (SELECT COUNT(*) FROM dim_date WHERE date_key BETWEEN p.d0 AND p.d1) AS days,
  (SELECT SUM(net_revenue) FROM fact_sales WHERE date_key BETWEEN p.py0 AND p.py1) AS net_revenue_py
FROM v_period p;

CREATE VIEW v_kpi_net_revenue AS SELECT period, net_revenue AS value FROM v_base;
CREATE VIEW v_kpi_gross_units_sold AS SELECT period, gross_units AS value FROM v_base;
CREATE VIEW v_kpi_average_order_value AS SELECT period, net_revenue * 1.0 / NULLIF(orders, 0) AS value FROM v_base;
CREATE VIEW v_kpi_return_rate AS SELECT period, returned_units * 1.0 / NULLIF(gross_units, 0) AS value FROM v_base;
CREATE VIEW v_kpi_gross_margin AS SELECT period, (net_revenue - cogs) / NULLIF(net_revenue, 0) AS value FROM v_base;
CREATE VIEW v_kpi_revenue_yoy AS SELECT period, (net_revenue - net_revenue_py) / NULLIF(net_revenue_py, 0) AS value FROM v_base;
CREATE VIEW v_kpi_operating_expense AS SELECT period, expense AS value FROM v_base;
CREATE VIEW v_kpi_expense_variance AS SELECT period, (expense - budget) / NULLIF(budget, 0) AS value FROM v_base;
CREATE VIEW v_kpi_operating_margin AS SELECT period, (net_revenue - cogs - expense) / NULLIF(net_revenue, 0) AS value FROM v_base;
CREATE VIEW v_kpi_inventory_value AS SELECT period, inventory_value AS value FROM v_base;
CREATE VIEW v_kpi_inventory_turns AS SELECT period, cogs / NULLIF(avg_inventory, 0) * 12 / months AS value FROM v_base;
CREATE VIEW v_kpi_days_on_hand AS SELECT period, avg_inventory / NULLIF(cogs * 1.0 / days, 0) AS value FROM v_base;

-- Monthly figures for checks and for the Power BI line charts.
CREATE VIEW v_kpi_monthly AS
SELECT d.year_month,
  (SELECT SUM(net_revenue) FROM fact_sales f WHERE f.date_key / 100 = CAST(replace(d.year_month, '-', '') AS INTEGER)) AS net_revenue,
  (SELECT SUM(cogs) FROM fact_sales f WHERE f.date_key / 100 = CAST(replace(d.year_month, '-', '') AS INTEGER)) AS cogs,
  (SELECT SUM(amount) FROM fact_expense f WHERE f.date_key / 100 = CAST(replace(d.year_month, '-', '') AS INTEGER)) AS expense,
  (SELECT SUM(budget_amount) FROM fact_budget f WHERE f.date_key / 100 = CAST(replace(d.year_month, '-', '') AS INTEGER)) AS budget,
  (SELECT SUM(inventory_value) FROM fact_inventory f WHERE f.date_key / 100 = CAST(replace(d.year_month, '-', '') AS INTEGER)) AS inventory_value
FROM (SELECT DISTINCT year_month FROM dim_date) d;
