# Running this project on my Windows laptop

Everything here is local and free. Jupyter and PostgreSQL do not need
any online account. pgAdmin is just a local program - you log in with
the password you set yourself while installing PostgreSQL.

## 1. Install the tools

1. **Python** - from python.org, tick "Add python.exe to PATH" during install.
2. **VS Code** - from code.visualstudio.com. Install the Python and
   Jupyter extensions inside VS Code.
3. **PostgreSQL** - from postgresql.org/download/windows. During install:
   - set a password for the `postgres` user and remember it
     (this is the password that goes in `.env`)
   - keep the default port 5432
   - pgAdmin 4 is included in the installer, keep it ticked
4. **Git** - from git-scm.com (only needed for pushing to GitHub later).

## 2. Get the project and Python libraries

Open PowerShell in the project folder:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 3. Create the database and .env file

1. Open pgAdmin, connect to the local server with your install password.
2. Right-click Databases -> Create -> Database, name it `supplychainiq`.
3. In the project folder, copy `.env.example` to `.env`:

```powershell
copy .env.example .env
```

4. Open `.env` and set `DB_PASSWORD` to the PostgreSQL password from
   step 1. The other values (localhost, 5432, supplychainiq, postgres)
   are already correct for a normal install. Never commit `.env`.

## 4. Run the pipeline

```powershell
python -m src.etl          # downloads the dataset, cleans it, exports samples
python -m src.load_to_db   # creates tables and loads PostgreSQL
python -m src.kpis         # prints the KPI summary
python -m src.ml           # demand forecast + customer segmentation
pytest                     # tests
```

The ETL download is about 44 MB from UCI. Reading the Excel file takes
a minute or two - that is normal.

## 5. Open the notebooks

```powershell
jupyter notebook
```

Then open `notebooks/01_data_cleaning_etl.ipynb`,
`02_eda.ipynb`, `03_machine_learning.ipynb` in order.
Or open them directly in VS Code.

## 6. Check the database in pgAdmin

In pgAdmin: supplychainiq -> Schemas -> public -> Tables.
You should see fact_sales (1,003,214 rows), dim_customer, dim_product,
dim_date, dim_country. Open the Query Tool and try the queries in
`sql/03_analysis_queries.sql`.

## 7. Later: Power BI Desktop

Power BI is a later phase. When I do it:

1. Install Power BI Desktop (free, Microsoft Store). Building and
   saving reports locally does not need a paid account.
2. Follow `powerbi/power_query_steps.md` to connect to PostgreSQL.
3. Check the totals match: revenue GBP 19,642,692.15, orders 39,516.
