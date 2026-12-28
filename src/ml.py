"""Phase 6 machine learning.

1. Product demand forecasting: weekly units sold for the top 20 products,
   time-based train/test split, Linear Regression vs Random Forest vs
   Gradient Boosting vs XGBoost (if installed). Metrics MAE / RMSE / MAPE.
2. Customer segmentation: RFM features + K-Means, silhouette score to pick k.
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, silhouette_score
from sklearn.preprocessing import StandardScaler

from src.etl import ROOT, valid_sales

RANDOM_STATE = 42


def weekly_demand_panel(sales: pd.DataFrame, top_n: int = 20) -> pd.DataFrame:
    top_products = (sales.groupby("stock_code")["quantity"].sum()
                    .sort_values(ascending=False).head(top_n).index)
    df = sales[sales["stock_code"].isin(top_products)].copy()
    df["week"] = df["invoice_date"].dt.to_period("W").apply(lambda p: p.start_time)
    panel = (df.groupby(["stock_code", "week"])["quantity"].sum()
             .rename("units").reset_index())
    # Fill missing product-weeks with 0 so lags are honest.
    weeks = pd.date_range(panel["week"].min(), panel["week"].max(), freq="W-MON")
    idx = pd.MultiIndex.from_product([top_products, weeks],
                                     names=["stock_code", "week"])
    panel = panel.set_index(["stock_code", "week"]).reindex(idx, fill_value=0)
    panel = panel.reset_index().sort_values(["stock_code", "week"])

    g = panel.groupby("stock_code")["units"]
    panel["lag_1"] = g.shift(1)
    panel["lag_2"] = g.shift(2)
    panel["lag_4"] = g.shift(4)
    panel["rolling_mean_4"] = g.transform(
        lambda s: s.shift(1).rolling(4).mean())
    panel["week_of_year"] = panel["week"].dt.isocalendar().week.astype(int)
    panel["month"] = panel["week"].dt.month
    panel["trend"] = panel.groupby("stock_code").cumcount()
    panel = pd.get_dummies(panel, columns=["stock_code"], prefix="prod")
    return panel.dropna().reset_index(drop=True)


def _models():
    models = {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(
            n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1),
        "Gradient Boosting": GradientBoostingRegressor(
            random_state=RANDOM_STATE),
    }
    try:
        from xgboost import XGBRegressor
        models["XGBoost"] = XGBRegressor(
            n_estimators=400, learning_rate=0.05, max_depth=5,
            random_state=RANDOM_STATE, n_jobs=-1)
    except ImportError:
        pass
    return models


def _score(y_test, pred):
    pred = np.clip(pred, 0, None)
    mask = np.asarray(y_test) > 0
    y = np.asarray(y_test, dtype=float)
    return {
        "MAE": round(float(mean_absolute_error(y, pred)), 2),
        "RMSE": round(float(np.sqrt(mean_squared_error(y, pred))), 2),
        "MAPE_pct": round(float(
            np.mean(np.abs((y[mask] - pred[mask]) / y[mask])) * 100), 2),
    }


def forecast_demand(sales: pd.DataFrame) -> dict:
    """Two views of demand forecasting.

    Main: total weekly units across all products. This is the number a
    warehouse team plans staffing/stock around, and it is much smoother.
    Secondary: weekly units for the top 20 products. Wholesale bulk orders
    (one order of 80,995 units in the test period) make product-level
    MAPE look bad, so I train that one on log1p(units) and report it
    honestly instead of hiding it.
    """
    weekly = sales.copy()
    weekly["week"] = weekly["invoice_date"].dt.to_period("W").apply(
        lambda p: p.start_time)
    tot = (weekly.groupby("week")
           .agg(units=("quantity", "sum"), revenue=("revenue", "sum"),
                orders=("invoice", "nunique"))
           .reset_index())
    for lag in (1, 2, 4, 8):
        tot[f"lag_{lag}"] = tot["units"].shift(lag)
        tot[f"revenue_lag_{lag}"] = tot["revenue"].shift(lag)
    tot["rolling_mean_4"] = tot["units"].shift(1).rolling(4).mean()
    tot["month"] = tot["week"].dt.month
    tot["week_of_year"] = tot["week"].dt.isocalendar().week.astype(int)
    tot["trend"] = range(len(tot))
    tot = tot.dropna().reset_index(drop=True)
    cutoff = tot["week"].quantile(0.8)
    train, test = tot[tot["week"] <= cutoff], tot[tot["week"] > cutoff]
    feature_cols = [c for c in tot.columns
                    if c not in ("week", "units", "revenue", "orders")]

    results, fitted = {}, {}
    for name, model in _models().items():
        model.fit(train[feature_cols], train["units"])
        results[name] = _score(test["units"], model.predict(test[feature_cols]))
        fitted[name] = model
    best_name = min(results, key=lambda n: results[n]["MAE"])

    models_dir = ROOT / "models"
    models_dir.mkdir(exist_ok=True)
    joblib.dump({"model": fitted[best_name], "features": feature_cols},
                models_dir / "demand_forecast_model.joblib")
    pd.DataFrame({"week": test["week"], "actual_units": test["units"],
                  "predicted_units": np.clip(
                      fitted[best_name].predict(test[feature_cols]), 0, None)}
                 ).to_csv(ROOT / "outputs" / "demand_forecast_test.csv",
                          index=False)

    # Secondary: top-20 product panel, log target.
    panel = weekly_demand_panel(sales)
    p_cut = panel["week"].quantile(0.8)
    p_train, p_test = panel[panel["week"] <= p_cut], panel[panel["week"] > p_cut]
    p_cols = [c for c in panel.columns if c not in ("week", "units")]
    panel_results = {}
    for name, model in _models().items():
        model.fit(p_train[p_cols], np.log1p(p_train["units"]))
        pred = np.expm1(model.predict(p_test[p_cols]))
        panel_results[name] = _score(p_test["units"], pred)

    return {
        "weekly_total": {
            "weeks": int(len(tot)),
            "train_weeks": int(len(train)),
            "test_weeks": int(len(test)),
            "test_from_week": str(test["week"].min().date()),
            "avg_weekly_units_test": round(float(test["units"].mean()), 2),
            "results": results,
            "best_model": best_name,
        },
        "top20_product_panel_log_target": {
            "panel_rows": int(len(panel)),
            "test_rows": int(len(p_test)),
            "avg_weekly_units_per_product_test": round(
                float(p_test["units"].mean()), 2),
            "max_weekly_units_one_product_test": int(p_test["units"].max()),
            "results": panel_results,
            "best_model": min(panel_results,
                              key=lambda n: panel_results[n]["MAE"]),
        },
    }


def rfm_table(sales: pd.DataFrame) -> pd.DataFrame:
    customers = sales.dropna(subset=["customer_id"]).copy()
    snapshot = customers["invoice_date"].max() + pd.Timedelta(days=1)
    rfm = customers.groupby("customer_id").agg(
        recency_days=("invoice_date", lambda s: (snapshot - s.max()).days),
        frequency=("invoice", "nunique"),
        monetary=("revenue", "sum"),
    ).reset_index()
    rfm = rfm[rfm["monetary"] > 0].reset_index(drop=True)
    rfm["customer_id"] = rfm["customer_id"].astype(int).astype(str)
    return rfm


def segment_customers(sales: pd.DataFrame) -> dict:
    rfm = rfm_table(sales)
    features = np.log1p(rfm[["recency_days", "frequency", "monetary"]])
    scaled = StandardScaler().fit_transform(features)

    scores = {}
    sample = min(3000, len(rfm))
    for k in range(2, 7):
        labels = KMeans(n_clusters=k, random_state=RANDOM_STATE,
                        n_init=10).fit_predict(scaled)
        scores[k] = round(float(silhouette_score(
            scaled, labels, sample_size=sample, random_state=RANDOM_STATE)), 4)
    best_k = max(scores, key=scores.get)

    kmeans = KMeans(n_clusters=best_k, random_state=RANDOM_STATE, n_init=10)
    rfm["segment"] = kmeans.fit_predict(scaled)

    profiles = (rfm.groupby("segment")
                .agg(customers=("customer_id", "count"),
                     avg_recency_days=("recency_days", "mean"),
                     avg_frequency=("frequency", "mean"),
                     avg_monetary_gbp=("monetary", "mean"),
                     total_monetary_gbp=("monetary", "sum"))
                .round(2).reset_index())
    profiles["customer_share_pct"] = (
        profiles["customers"] / profiles["customers"].sum() * 100).round(2)
    profiles["revenue_share_pct"] = (
        profiles["total_monetary_gbp"]
        / profiles["total_monetary_gbp"].sum() * 100).round(2)

    models_dir = ROOT / "models"
    models_dir.mkdir(exist_ok=True)
    joblib.dump(kmeans, models_dir / "customer_segmentation_kmeans.joblib")
    rfm.to_csv(ROOT / "outputs" / "customer_segments.csv", index=False)
    profiles.to_csv(ROOT / "outputs" / "segment_profiles.csv", index=False)

    return {
        "customers_segmented": int(len(rfm)),
        "silhouette_by_k": {str(k): v for k, v in scores.items()},
        "chosen_k": int(best_k),
        "profiles": profiles.to_dict("records"),
    }


if __name__ == "__main__":
    from src.etl import load_cleaned
    sales = valid_sales(load_cleaned())
    report = {
        "demand_forecasting": forecast_demand(sales),
        "customer_segmentation": segment_customers(sales),
    }
    out = ROOT / "outputs" / "ml_metrics.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))
