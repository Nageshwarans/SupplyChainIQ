# Connecting Power BI Desktop to PostgreSQL (later phase)

Do this on Windows after the PostgreSQL load works
(see `docs/windows-setup.md`).

1. Install Power BI Desktop (free from Microsoft Store or powerbi.microsoft.com).
   No paid account is needed to build and save a report locally.
2. Open Power BI Desktop -> Get Data -> Database -> PostgreSQL database.
   If it asks for the Npgsql provider, install it from the link Power BI shows.
3. Server: `localhost:5432`, Database: `supplychainiq`.
   Data Connectivity mode: Import (the fact table is about 1M rows, fine).
4. Sign in with user `postgres` and the password from your `.env` file.
5. In Navigator, tick `fact_sales`, `dim_customer`, `dim_product`,
   `dim_date`, `dim_country`. Click Transform Data first if you want to
   check types in Power Query:
   - fact_sales[date] as Date, quantity as Whole Number,
     unit_price and revenue as Decimal Number.
   - No cleaning steps are needed - the ETL already cleaned the data.
6. Load. In Model view, check the five relationships listed in
   `data_model.md` and mark dim_date as the date table.
7. Create the measures from `dax_measures.dax` (New Measure, paste one by one).
8. Build the three pages listed in `data_model.md`, add year/month/country
   slicers, and save as `SupplyChainIQ.pbix`.

Expected check numbers on the executive page: total revenue
GBP 19,642,692.15, orders 39,516, avg order value GBP 497.08.
If Power BI shows those, the model is correct.
