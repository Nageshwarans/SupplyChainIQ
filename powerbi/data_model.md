# Power BI data model (later phase, Windows)

The dashboard itself will be built later in Power BI Desktop on Windows.
Everything needed for it is already prepared: the star schema tables in
PostgreSQL, the relationships below, the DAX measures in
`dax_measures.dax`, and the connection steps in `power_query_steps.md`.

![Data model](../assets/data_model_diagram.png)

## Tables

| Table | Rows | Grain |
|---|---|---|
| fact_sales | 1,003,214 | one row per invoice line |
| dim_customer | 5,852 | one row per known customer |
| dim_product | 4,707 | one row per product |
| dim_date | 739 | one row per day, 2009-12-01 to 2011-12-09 |
| dim_country | 43 | one row per country |

## Relationships (all one-to-many, single direction, dimension to fact)

- dim_product[stock_code] -> fact_sales[stock_code]
- dim_customer[customer_id] -> fact_sales[customer_id]
- dim_date[date] -> fact_sales[date] (mark dim_date as the date table)
- dim_country[country] -> fact_sales[country]
- dim_country[country] -> dim_customer[country]

These are the same foreign keys already enforced in PostgreSQL
(`sql/01_schema.sql`), so Power BI should detect most of them itself.

## Planned dashboard pages

1. Executive: revenue, orders, avg order value, monthly trend, UK vs rest.
2. Product and customer: top products, top customers, repeat customer share.
3. Geography and trend: revenue by country (map), weekday pattern, MoM growth.

Slicers: year, month, country. All measures are in `dax_measures.dax`.
