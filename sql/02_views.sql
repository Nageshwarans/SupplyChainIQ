-- Views I use for reporting and for the Power BI model later.

CREATE OR REPLACE VIEW vw_monthly_revenue AS
SELECT
    d.year,
    d.month,
    d.month_name,
    COUNT(DISTINCT f.invoice) AS orders,
    SUM(f.quantity)           AS units_sold,
    SUM(f.revenue)            AS revenue_gbp
FROM fact_sales f
JOIN dim_date d ON d.date = f.date
GROUP BY d.year, d.month, d.month_name;

CREATE OR REPLACE VIEW vw_country_revenue AS
SELECT
    country,
    COUNT(DISTINCT invoice)     AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    SUM(revenue)                AS revenue_gbp
FROM fact_sales
GROUP BY country;

CREATE OR REPLACE VIEW vw_product_revenue AS
SELECT
    f.stock_code,
    p.description,
    SUM(f.quantity) AS units_sold,
    SUM(f.revenue)  AS revenue_gbp
FROM fact_sales f
JOIN dim_product p ON p.stock_code = f.stock_code
GROUP BY f.stock_code, p.description;

CREATE OR REPLACE VIEW vw_customer_rfm AS
SELECT
    customer_id,
    MAX(date)                AS last_order_date,
    COUNT(DISTINCT invoice)  AS frequency,
    SUM(revenue)             AS monetary_gbp
FROM fact_sales
WHERE customer_id IS NOT NULL
GROUP BY customer_id;
