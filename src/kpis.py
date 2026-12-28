"""KPI calculations from the cleaned transactions. All values are computed
from the real UCI Online Retail II data, nothing is hard-coded."""
import json
from pathlib import Path

import pandas as pd

from src.etl import ROOT, load_cleaned, valid_sales


def compute_kpis(df: pd.DataFrame) -> dict:
    sales = valid_sales(df)
    cancels = df[df["is_cancellation"] & df["is_product"]]

    orders = sales.groupby("invoice")["revenue"].sum()
    customers = sales.dropna(subset=["customer_id"])
    orders_per_customer = customers.groupby("customer_id")["invoice"].nunique()

    monthly = sales.groupby("month")["revenue"].sum()
    country = sales.groupby("country")["revenue"].sum().sort_values(ascending=False)
    products = (sales.groupby(["stock_code", "description"])["revenue"]
                .sum().sort_values(ascending=False))

    kpis = {
        "date_from": str(sales["invoice_date"].min().date()),
        "date_to": str(sales["invoice_date"].max().date()),
        "valid_sale_rows": int(len(sales)),
        "total_revenue_gbp": round(float(sales["revenue"].sum()), 2),
        "total_orders": int(sales["invoice"].nunique()),
        "total_customers_known": int(sales["customer_id"].nunique()),
        "total_products": int(sales["stock_code"].nunique()),
        "total_countries": int(sales["country"].nunique()),
        "avg_order_value_gbp": round(float(orders.mean()), 2),
        "median_order_value_gbp": round(float(orders.median()), 2),
        "avg_items_per_order": round(
            float(sales.groupby("invoice")["quantity"].sum().mean()), 2),
        "guest_checkout_row_share_pct": round(
            float(sales["customer_id"].isna().mean() * 100), 2),
        "repeat_customer_share_pct": round(
            float((orders_per_customer > 1).mean() * 100), 2),
        "cancellation_rows": int(len(cancels)),
        "cancelled_value_gbp": round(float(-cancels["revenue"].sum()), 2),
        "cancellation_value_share_pct": round(
            float(-cancels["revenue"].sum() / sales["revenue"].sum() * 100), 2),
        "top_country": str(country.index[0]),
        "top_country_revenue_share_pct": round(
            float(country.iloc[0] / country.sum() * 100), 2),
        "best_month": str(monthly.idxmax()),
        "best_month_revenue_gbp": round(float(monthly.max()), 2),
        "top_product": f"{products.index[0][0]} - {products.index[0][1]}",
        "top_product_revenue_gbp": round(float(products.iloc[0]), 2),
    }
    return kpis


if __name__ == "__main__":
    df = load_cleaned()
    kpis = compute_kpis(df)
    out = ROOT / "outputs" / "kpi_summary.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(kpis, indent=2))
    print(json.dumps(kpis, indent=2))
