# My interview notes for SupplyChainIQ

Study notes for myself, so I can explain this project without bluffing.
Everything below is from the actual run. If I don't know something,
I will say so and explain how I would find out.

## 2-minute explanation

"SupplyChainIQ is an end-to-end analytics project on real transaction
data - the Online Retail II dataset from UCI, about 1.07 million
invoice lines from a UK giftware wholesaler over two years.

First I cleaned the data in Python: removed 34,335 duplicate rows,
flagged cancellations and non-product codes like postage, and defined
a valid sale, which gave about 1 million sale rows and GBP 19.6 million
revenue. Then I loaded it into PostgreSQL as a star schema - one fact
table and customer, product, date and country dimensions - and answered
business questions with SQL. In EDA I found November is the peak month,
the UK is 85.5% of revenue, and 72% of known customers repeat.

For machine learning I did two things. Demand forecasting: predict
weekly units sold using lag and rolling features, time-based split,
compared Linear Regression, Random Forest, Gradient Boosting and
XGBoost - Random Forest was best at about 18% MAPE. And customer
segmentation with RFM and K-Means, where about 40% of customers bring
about 88% of known-customer revenue.

The Power BI dashboard is my next phase - the star schema, DAX measures
and connection steps are ready, I will build it in Power BI Desktop
on Windows."

## Phase by phase - what I did and why

1. **Setup/data**: chose a real public dataset instead of making up
   data, so results are honest. UCI Online Retail II, CC BY licence.
2. **ETL (Python/pandas)**: inspected first, then cleaned with rules I
   can defend. Cancellations flagged, not deleted, so returns can be
   measured (3.65% of revenue). Guest checkouts kept for revenue but
   excluded from customer analysis. Outliers flagged, not removed,
   because bulk wholesale orders are real.
3. **PostgreSQL**: star schema because it is the standard shape for
   BI tools and fast aggregation. Primary/foreign keys enforce that
   every fact row matches a real product/date/country. Loaded with
   COPY in chunks because row-by-row inserts were too slow for 1M rows.
4. **EDA**: monthly trend, country, product, weekday, order value,
   repeat customers, cancellations. Watch out: Dec 2009 and Dec 2011
   are partial months.
5. **Power BI**: later phase. Model, relationships, DAX and Power
   Query steps are prepared in `powerbi/`. I will not claim a finished
   dashboard until I build it.
6. **ML**: forecasting with a time-based split (random split would
   leak future data). RFM + K-Means with log transform because spend
   is skewed, silhouette score to choose k.
7. **Documentation/tests**: README, data dictionary, this guide,
   pytest tests, and a validation script that loads a real PostgreSQL,
   runs all 12 SQL queries and checks DB revenue equals pandas revenue.

## Likely questions, short answers

- **Why a star schema?** Fact table holds measures, dimensions hold
  context. Simple joins, fast grouping, and Power BI expects this shape.
- **How did you handle missing customer IDs?** 23% of rows are guest
  checkout. Kept for revenue KPIs, excluded from RFM/segmentation.
- **Why not delete outliers?** Biggest line is 80,995 units - a real
  bulk order. Deleting would understate revenue. I flag them and use
  a log target for product-level forecasting.
- **Why time-based split?** Forecasting must test on the future.
  Random split leaks and gives fake-good scores.
- **What is MAPE / MAE / RMSE?** MAE = average error in units.
  RMSE penalises big misses more. MAPE = average error as a percent.
  Weekly demand MAPE about 18% means typical forecast is off by ~18%.
- **Why did product-level forecasting do worse?** Single bulk orders
  spike one product-week to 80,995 units. Aggregate weekly demand is
  smoother and more useful for planning.
- **How did you choose k in K-Means?** Silhouette score for k=2..6,
  k=2 scored highest (0.44) and the two segments are easy to act on.
- **What would you do next?** Power BI dashboard, "weeks to Christmas"
  feature for forecasting, product-level forecast with promotion data,
  and capturing customer IDs at checkout to reduce guest rows.
- **Is the data real?** Yes, UCI Online Retail II, real UK retailer
  transactions, cited in the data dictionary. My cleaning, schema,
  analysis and models are my work on top of it.

## What to open while explaining

1. `notebooks/01_data_cleaning_etl.ipynb` - raw shape, problems, rules.
2. `sql/01_schema.sql` + `assets/data_model_diagram.png` - star schema.
3. pgAdmin tables / `outputs/query_results.md` - SQL answers.
4. `notebooks/02_eda.ipynb` - monthly trend and country charts.
5. `notebooks/03_machine_learning.ipynb` - model comparison table,
   forecast chart, segment profiles.
6. `powerbi/data_model.md` - what the dashboard phase will look like.
