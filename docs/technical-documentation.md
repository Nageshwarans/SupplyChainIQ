# Technical documentation

## Architecture

```
UCI Online Retail II (Excel, 44 MB zip)
        |  src/etl.py  (download, inspect, clean, flag)
        v
data/processed/cleaned_transactions.csv.gz   (1,033,036 rows, local only)
        |                                   |
        | src/load_to_db.py                 | notebooks 02/03, src/kpis.py, src/ml.py
        v                                   v
PostgreSQL star schema               EDA, KPIs, forecasting, segmentation
fact_sales 1,003,214 rows            outputs/*.json, assets/*.png, models/
dim_customer / dim_product /
dim_date / dim_country
        |
        v  (later phase, Windows)
Power BI Desktop - model + DAX ready in powerbi/
```

## Phase status against my roadmap

| Phase | Status | Where |
|---|---|---|
| 1 Setup & data collection | Done | `src/etl.py` download, `docs/data-dictionary.md` |
| 2 Data engineering | Done | `notebooks/01_data_cleaning_etl.ipynb`, `src/etl.py` |
| 3 Database (PostgreSQL) | Done and validated | `sql/`, `src/load_to_db.py`, `scripts/validate_pipeline.py` |
| 4 EDA | Done | `notebooks/02_eda.ipynb`, `assets/` |
| 5 Power BI | Later phase (Windows) | `powerbi/` model, DAX, connection steps ready |
| 6 Machine learning | Done | `notebooks/03_machine_learning.ipynb`, `src/ml.py`, `docs/ml-evaluation-report.md` |
| 7 Integration & documentation | Done except Power BI | this file, README, interview guide/presentation |

## Key decisions

- **Real data only.** Headline numbers come from UCI Online Retail II.
  An earlier synthetic version of this project was removed so nothing
  in the repo mixes made-up data with real results.
- **Valid sale definition** is explicit and counted: not a cancellation,
  product stock code, quantity > 0, price > 0. 1,003,214 of 1,033,036
  cleaned rows.
- **Cancellations flagged, not deleted**, so returns are measurable:
  17,914 product cancellation rows, GBP 716,425.97, 3.65% of revenue.
- **Guest checkouts** (22.59% of sale rows have no customer id) count
  toward revenue but are excluded from customer-level work.
- **Outliers flagged, kept.** Wholesale bulk orders are real
  (max line 80,995 units).
- **Star schema** with PK/FK constraints. Loader uses chunked COPY;
  row-by-row inserts were too slow and a single 1M-row COPY buffer
  was memory-heavy.
- **Validation**: `scripts/validate_pipeline.py` starts a temporary
  PostgreSQL 16.2, loads everything through the same code path as a
  real install, runs all 12 analysis queries, and checks database
  revenue (GBP 19,642,692.15) and orders (39,516) match pandas,
  with 0 orphan fact rows. See `outputs/db_validation.json` and
  `outputs/query_results.md`.
- **Forecasting split is time-based.** Product-level forecasting is
  reported honestly alongside the aggregate model.
- **Secrets**: database settings come from `.env` (gitignored).
  `.env.example` holds placeholders only.

## Reproducing

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: see docs/windows-setup.md
pip install -r requirements.txt
cp .env.example .env   # fill in your PostgreSQL password
python -m src.etl
python -m src.load_to_db
python -m src.kpis
python -m src.ml
pytest
```

Random seeds are fixed (42) for the ML models. The dataset download
is the only network step.

## Limitations

- Power BI dashboard is not built yet - it needs Power BI Desktop on
  Windows. Model, DAX and steps are prepared; no fake .pbix is included.
- December 2009 and December 2011 are partial months.
- No cost/margin, stock level or promotion data in the source, so
  profit and true inventory analysis are not possible from this dataset.
- Product-level demand is dominated by single bulk orders; aggregate
  weekly forecasting (MAPE about 18%) is the planning-grade number.
