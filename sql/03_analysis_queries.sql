-- Business questions answered with SQL on the star schema.
-- Each query is run by scripts/validate_pipeline.py and the first
-- rows of every result are saved to outputs/query_results.md.

-- Q1: Total revenue, orders and average order value
SELECT
    SUM(revenue) AS total_revenue_gbp,
    COUNT(DISTINCT invoice) AS total_orders,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice), 2) AS avg_order_value_gbp
FROM fact_sales;

-- Q2: Revenue by month (sales trend)
SELECT year, month, month_name, orders, units_sold, revenue_gbp
FROM vw_monthly_revenue
ORDER BY year, month;

-- Q3: Top 10 countries by revenue
SELECT country, orders, customers, revenue_gbp
FROM vw_country_revenue
ORDER BY revenue_gbp DESC
LIMIT 10;

-- Q4: UK vs rest of world revenue share
SELECT
    CASE WHEN country = 'United Kingdom' THEN 'United Kingdom'
         ELSE 'Rest of world' END AS market,
    SUM(revenue) AS revenue_gbp,
    ROUND(SUM(revenue) * 100.0 / SUM(SUM(revenue)) OVER (), 2) AS share_pct
FROM fact_sales
GROUP BY market;

-- Q5: Top 10 products by revenue
SELECT stock_code, description, units_sold, revenue_gbp
FROM vw_product_revenue
ORDER BY revenue_gbp DESC
LIMIT 10;

-- Q6: Top 10 products by units sold
SELECT stock_code, description, units_sold, revenue_gbp
FROM vw_product_revenue
ORDER BY units_sold DESC
LIMIT 10;

-- Q7: Top 10 customers by spend
SELECT customer_id, frequency AS orders, monetary_gbp, last_order_date
FROM vw_customer_rfm
ORDER BY monetary_gbp DESC
LIMIT 10;

-- Q8: Repeat customers - how many ordered more than once
SELECT
    COUNT(*) AS known_customers,
    SUM(CASE WHEN frequency > 1 THEN 1 ELSE 0 END) AS repeat_customers,
    ROUND(AVG(frequency), 2) AS avg_orders_per_customer
FROM vw_customer_rfm;

-- Q9: Revenue by weekday
SELECT d.weekday, COUNT(DISTINCT f.invoice) AS orders, SUM(f.revenue) AS revenue_gbp
FROM fact_sales f
JOIN dim_date d ON d.date = f.date
GROUP BY d.weekday
ORDER BY revenue_gbp DESC;

-- Q10: Guest checkout share (rows with no customer id)
SELECT
    COUNT(*) AS sale_rows,
    SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) AS guest_rows,
    ROUND(SUM(CASE WHEN customer_id IS NULL THEN 1 ELSE 0 END) * 100.0
          / COUNT(*), 2) AS guest_share_pct
FROM fact_sales;

-- Q11: Monthly revenue growth using LAG
SELECT
    year, month, revenue_gbp,
    LAG(revenue_gbp) OVER (ORDER BY year, month) AS prev_month_revenue,
    ROUND((revenue_gbp - LAG(revenue_gbp) OVER (ORDER BY year, month)) * 100.0
          / LAG(revenue_gbp) OVER (ORDER BY year, month), 2) AS growth_pct
FROM vw_monthly_revenue
ORDER BY year, month;

-- Q12: Best selling product in each year
SELECT year, stock_code, description, revenue_gbp
FROM (
    SELECT
        d.year, f.stock_code, p.description,
        SUM(f.revenue) AS revenue_gbp,
        ROW_NUMBER() OVER (PARTITION BY d.year
                           ORDER BY SUM(f.revenue) DESC) AS rn
    FROM fact_sales f
    JOIN dim_date d ON d.date = f.date
    JOIN dim_product p ON p.stock_code = f.stock_code
    GROUP BY d.year, f.stock_code, p.description
) ranked
WHERE rn = 1
ORDER BY year;
