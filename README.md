# SupplyChainIQ Analytics

Hi, I am Nageshwaran S, a fresher looking for data analyst roles.
This is my end-to-end project: real transaction data, cleaned in
Python, loaded into PostgreSQL as a star schema, analysed with SQL
and notebooks, then demand forecasting and customer segmentation
with scikit-learn. The Power BI dashboard is my next phase - the
data model, DAX measures and connection steps are ready in
`powerbi/`, and I will build it in Power BI Desktop on Windows.

## Data

Online Retail II from the UCI Machine Learning Repository - real
transactions from a UK online giftware wholesaler, Dec 2009 to
Dec 2011, 1,067,371 invoice lines.
Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii
(CC BY 4.0, details in `docs/data-dictionary.md`).

## What I did, phase by phase

1. **Setup and data collection** - downloaded the dataset with a
   script (`src/etl.py`), documented columns and licence.
2. **Data engineering** - inspected quality, dropped 34,335 exact
   duplicates, flagged cancellations and non-product codes
   (postage, bank charges), defined a valid sale, engineered
   revenue and date features, exported cleaned data.
   Notebook: `notebooks/01_data_cleaning_etl.ipynb`
3. **PostgreSQL** - star schema with primary/foreign keys
   (`sql/01_schema.sql`), views, and 12 business queries.
   Loader uses SQLAlchemy + psycopg with chunked COPY.
   Validated on a real PostgreSQL 16.2: database revenue and
   orders match pandas exactly, 0 orphan rows.
4. **EDA** - revenue trend, countries, products, order values,
   repeat customers, cancellations.
   Notebook: `notebooks/02_eda.ipynb`
5. **Power BI (later phase)** - star model, relationships, DAX
   measures and Power Query connection steps prepared in `powerbi/`.
   Dashboard to be built in Power BI Desktop on Windows.
6. **Machine learning** - weekly demand forecasting (Linear
   Regression vs Random Forest vs Gradient Boosting vs XGBoost,
   time-based split) and RFM + K-Means customer segmentation.
   Notebook: `notebooks/03_machine_learning.ipynb`,
   report: `docs/ml-evaluation-report.md`
7. **Documentation** - data dictionary, technical documentation,
   Windows setup guide, interview notes and presentation outline
   in `docs/`. Tests in `tests/`.

## Results from my run

- Valid sales: 1,003,214 rows, revenue **GBP 19,642,692.15**,
  39,516 orders, average order value GBP 497.08
- 5,852 known customers, 4,707 products, 43 countries
- UK is 85.53% of revenue; November is the peak month both years
- 72.35% of known customers ordered more than once
- Cancellations: GBP 716,425.97, about 3.65% of revenue
- Guest checkout: 22.59% of sale rows have no customer id
- Demand forecast (weekly units): Random Forest best,
  MAE 27,878 units, MAPE 18.04% on the last 19 weeks
- Segmentation: 39.5% of known customers (regular buyers) bring
  87.6% of known-customer revenue

![Monthly revenue](assets/monthly_revenue_trend.png)
![Data model](assets/data_model_diagram.png)
![Demand forecast](assets/demand_forecast_vs_actual.png)

## Run it

Windows step-by-step: `docs/windows-setup.md` (Python, VS Code,
Jupyter, PostgreSQL + pgAdmin, `.env` setup, later Power BI).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # fill in your PostgreSQL password
python -m src.etl                # download + clean the data
python -m src.load_to_db         # load PostgreSQL star schema
python -m src.kpis
python -m src.ml
pytest
```

The raw download (44 MB) and cleaned file stay local and are
gitignored; `data/sample/` has 1,000-row samples so the repo shows
the data shape. Database password goes in `.env`, never in git.

## Project structure

```
notebooks/   01 cleaning/ETL, 02 EDA, 03 machine learning (executed)
src/         etl.py, load_to_db.py, kpis.py, ml.py
sql/         schema, views, analysis queries
powerbi/     data model, DAX measures, Power Query steps (later phase)
docs/        data dictionary, technical doc, Windows setup, interview notes
assets/      charts and data model diagram
outputs/     cleaning/KPI/ML/DB validation results, query results
models/      saved forecast and segmentation models
data/sample/ 1,000-row samples of cleaned and star-schema tables
tests/       pytest tests for ETL and ML helpers
```
