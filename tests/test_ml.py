import numpy as np
import pandas as pd

from src.ml import rfm_table, weekly_demand_panel


def fake_sales(weeks=30):
    rows = []
    rng = np.random.default_rng(0)
    for w in range(weeks):
        for p in range(3):
            rows.append({
                "invoice": f"{1000 + w}-{p}",
                "stock_code": f"8500{p}",
                "quantity": int(100 + 10 * w + rng.integers(0, 20)),
                "revenue": 500.0,
                "customer_id": 12345.0,
                "invoice_date": pd.Timestamp("2011-01-03") + pd.Timedelta(weeks=w),
            })
    return pd.DataFrame(rows)


def test_weekly_panel_has_lags_and_no_missing():
    panel = weekly_demand_panel(fake_sales(), top_n=3)
    assert not panel.isna().any().any()
    assert {"lag_1", "lag_2", "lag_4", "rolling_mean_4"} <= set(panel.columns)


def test_rfm_table():
    rfm = rfm_table(fake_sales())
    assert len(rfm) == 1
    assert rfm.iloc[0]["frequency"] == 90
    assert rfm.iloc[0]["monetary"] == 90 * 500.0
    assert rfm.iloc[0]["recency_days"] == 1
