# Machine learning evaluation report

All numbers below are from the actual run (`outputs/ml_metrics.json`),
on valid sales from the real UCI Online Retail II data.

## 1. Demand forecasting

### Main model: total weekly units

- Target: units sold per week, all products.
- Features: lag 1/2/4/8 weeks, revenue lags, 4-week rolling mean,
  month, week of year, trend.
- Split: time-based. 77 weeks train, last 19 weeks test
  (from 2011-08-01). Average test week: 140,452 units.

| Model | MAE (units) | RMSE (units) | MAPE |
|---|---|---|---|
| Linear Regression | 30,513 | 42,237 | 18.92% |
| **Random Forest** | **27,878** | **38,754** | **18.04%** |
| Gradient Boosting | 32,490 | 43,690 | 20.81% |
| XGBoost | 40,091 | 49,819 | 26.27% |

Random Forest is saved to `models/demand_forecast_model.joblib`.
Test predictions are in `outputs/demand_forecast_test.csv`,
chart in `assets/demand_forecast_vs_actual.png`.

Reading the result: a typical weekly forecast is off by about 18%.
Useful for rough stock and staffing plans, not exact commitments.
The November Christmas peak is under-predicted; a "weeks to
Christmas" feature is the next improvement I would try.

### Secondary: top-20 product panel (log target)

- 2,040 product-weeks, 400 in test. Average 749 units per
  product-week, but the maximum is 80,995 (one bulk order).
- Best model Gradient Boosting: MAE 494 units, MAPE 79.87%.
- Conclusion: product-level weekly demand in wholesale data is
  dominated by single bulk orders. Aggregate forecasting is the
  reliable planning number; product-level needs order-pipeline
  information, not just history.

## 2. Customer segmentation (RFM + K-Means)

- 5,852 known customers (guest checkouts excluded).
- Features: recency days, frequency, monetary; log1p + standardised.
- Silhouette scores: k=2: 0.4444, k=3: 0.3508, k=4: 0.3652,
  k=5: 0.3404, k=6: 0.3358. Chosen k=2.

| Segment | Customers | Share | Avg recency | Avg orders | Avg spend | Revenue share |
|---|---|---|---|---|---|---|
| Occasional / lapsed | 3,540 | 60.5% | 298 days | 2.1 | GBP 600 | 12.4% |
| Regular buyers | 2,312 | 39.5% | 51 days | 12.6 | GBP 6,465 | 87.6% |

Recommendations:
- Regular buyers: protect the relationship - priority stock in
  Oct-Nov, early Christmas catalogue, account contact.
- Occasional/lapsed: low-cost win-back offers; do not spend heavily.
- Fix guest checkout capture so more customers can be segmented.

Model saved to `models/customer_segmentation_kmeans.joblib`,
profiles in `outputs/segment_profiles.csv`.
