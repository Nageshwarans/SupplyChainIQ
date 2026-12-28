# SupplyChainIQ

This is my supply chain analytics project. I wanted to do one full
project instead of only small notebooks, so I took a real retail
dataset and worked on it step by step - cleaning, SQL, EDA and
then some ML.

Dataset is Online Retail II from UCI. It has transactions from a
UK based online gift shop, from Dec 2009 to Dec 2011. Total
1,067,371 rows.
https://archive.ics.uci.edu/dataset/502/online+retail+ii

## What I have done

First I cleaned the data in Python. There were duplicate rows,
cancelled orders, missing customer ids and some non product rows
like postage. After cleaning I got 1,003,214 valid sales rows.
This part is in `notebooks/01_data_cleaning_etl.ipynb`.

Then I made a star schema in PostgreSQL - one fact table and
customer, product, date, country dimension tables. SQL files are
in `sql/` folder. I also wrote some business queries like monthly
revenue, top products, repeat customers and country wise sales.

For EDA I checked revenue trend, top countries, top products,
order value and cancellations. Notebook is
`notebooks/02_eda.ipynb`. Charts are inside the notebook.

In ML part I tried weekly demand forecasting. I compared Linear
Regression, Random Forest, Gradient Boosting and XGBoost.
Random Forest gave better result, MAPE around 18%. I also did
RFM + K-Means for customer segmentation. This is in
`notebooks/03_machine_learning.ipynb`.

Power BI dashboard is still pending. I have prepared the data
model, DAX measures and connection steps in `powerbi/` folder.
I will build the dashboard in Power BI Desktop on Windows and
update this repo after that.

## Some results

- Total revenue: GBP 19,642,692
- Total orders: 39,516
- Average order value: GBP 497
- UK alone is 85.53% of revenue
- November month sales is high in both years
- 72.35% customers purchased more than once
- Regular customers are 39.5% but they give 87.6% of known
  customer revenue
![Monthly revenue](assets/monthly_revenue_trend.png)
![Demand forecast](assets/demand_forecast_vs_actual.png)
![Customer segments](assets/customer_segments.png)

One thing I understood from this data is, few regular customers
are giving most of the revenue. So retaining them is more
important than only getting new customers.

## How to run

I have written Windows setup steps in `docs/windows-setup.md`.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m src.etl
python -m src.load_to_db
python -m src.kpis
python -m src.ml
```

Raw data is big so I did not upload full data. Sample data is in
`data/sample/` folder. Put your PostgreSQL password in `.env`
file, don't upload that file to GitHub.

## Folders

- `notebooks/` - cleaning, EDA and ML notebooks
- `src/` - python scripts
- `sql/` - schema and queries
- `powerbi/` - model and DAX measures, dashboard pending
- `docs/` - data dictionary, setup guide and my notes
- `outputs/` - results from my run
- `data/sample/` - sample cleaned data

## Next I want to do

- Build Power BI dashboard and add screenshots
- Add chart images in assets folder
- Improve demand forecasting for product level, currently that
  result is not that good because of bulk orders
