-- SupplyChainIQ star schema for PostgreSQL.
-- One fact table (fact_sales, one row per invoice line) and four
-- dimension tables. The same tables are what Power BI will connect to
-- later, so the relationships here match the Power BI data model.

DROP TABLE IF EXISTS fact_sales;
DROP TABLE IF EXISTS dim_customer;
DROP TABLE IF EXISTS dim_product;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_country;

CREATE TABLE dim_country (
    country TEXT PRIMARY KEY
);

CREATE TABLE dim_customer (
    customer_id TEXT PRIMARY KEY,
    country     TEXT NOT NULL REFERENCES dim_country (country),
    first_order DATE,
    last_order  DATE
);

CREATE TABLE dim_product (
    stock_code     TEXT PRIMARY KEY,
    description    TEXT,
    avg_unit_price NUMERIC(10, 2)
);

CREATE TABLE dim_date (
    date       DATE PRIMARY KEY,
    year       INT NOT NULL,
    month      INT NOT NULL,
    month_name TEXT NOT NULL,
    day        INT NOT NULL,
    weekday    TEXT NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE fact_sales (
    sales_id    SERIAL PRIMARY KEY,
    invoice     TEXT NOT NULL,
    stock_code  TEXT NOT NULL REFERENCES dim_product (stock_code),
    customer_id TEXT REFERENCES dim_customer (customer_id),
    country     TEXT NOT NULL REFERENCES dim_country (country),
    date        DATE NOT NULL REFERENCES dim_date (date),
    quantity    INT NOT NULL CHECK (quantity > 0),
    unit_price  NUMERIC(10, 2) NOT NULL CHECK (unit_price > 0),
    revenue     NUMERIC(12, 2) NOT NULL
);

CREATE INDEX idx_fact_sales_date ON fact_sales (date);
CREATE INDEX idx_fact_sales_customer ON fact_sales (customer_id);
CREATE INDEX idx_fact_sales_product ON fact_sales (stock_code);
CREATE INDEX idx_fact_sales_invoice ON fact_sales (invoice);
