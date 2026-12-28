"""Charts for the README / EDA, all from the real cleaned data."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.etl import ROOT, load_cleaned, valid_sales

sns.set_theme(style="whitegrid")
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(ASSETS / name, dpi=130)
    plt.close(fig)
    print("saved", name)


def main():
    sales = valid_sales(load_cleaned())

    monthly = sales.groupby("month")["revenue"].sum()
    fig, ax = plt.subplots(figsize=(11, 4))
    monthly.plot(ax=ax, marker="o", ms=3)
    ax.set_title("Monthly revenue (GBP) - note Dec 2009 and Dec 2011 are partial months")
    ax.set_ylabel("Revenue (GBP)")
    plt.setp(ax.get_xticklabels(), rotation=60, ha="right")
    save(fig, "monthly_revenue_trend.png")

    country = (sales[sales["country"] != "United Kingdom"]
               .groupby("country")["revenue"].sum()
               .sort_values(ascending=False).head(10))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    country.sort_values().plot.barh(ax=ax)
    ax.set_title("Top 10 countries by revenue, excluding UK (85.5% of revenue)")
    ax.set_xlabel("Revenue (GBP)")
    save(fig, "revenue_by_country_excl_uk.png")

    products = (sales.groupby("description")["revenue"].sum()
                .sort_values(ascending=False).head(10))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    products.sort_values().plot.barh(ax=ax)
    ax.set_title("Top 10 products by revenue")
    ax.set_xlabel("Revenue (GBP)")
    save(fig, "top_products.png")

    order_value = sales.groupby("invoice")["revenue"].sum()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.hist(order_value[order_value < 2000], bins=50)
    ax.set_title("Order value distribution (orders under GBP 2,000)")
    ax.set_xlabel("Order value (GBP)")
    ax.set_ylabel("Orders")
    save(fig, "order_value_distribution.png")

    weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday",
                     "Friday", "Saturday", "Sunday"]
    weekday = sales.groupby("weekday")["revenue"].sum().reindex(weekday_order)
    fig, ax = plt.subplots(figsize=(9, 4))
    weekday.plot.bar(ax=ax)
    ax.set_title("Revenue by weekday")
    ax.set_ylabel("Revenue (GBP)")
    save(fig, "revenue_by_weekday.png")

    forecast = pd.read_csv(ROOT / "outputs" / "demand_forecast_test.csv",
                           parse_dates=["week"])
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(forecast["week"], forecast["actual_units"], marker="o", label="Actual")
    ax.plot(forecast["week"], forecast["predicted_units"], marker="o",
            label="Predicted (Random Forest)")
    ax.set_title("Weekly demand forecast vs actual (test period)")
    ax.set_ylabel("Units sold per week")
    ax.legend()
    save(fig, "demand_forecast_vs_actual.png")

    segments = pd.read_csv(ROOT / "outputs" / "customer_segments.csv")
    fig, ax = plt.subplots(figsize=(9, 4.5))
    sns.scatterplot(data=segments, x="frequency", y="monetary",
                    hue="segment", alpha=0.5, ax=ax)
    ax.set_yscale("log")
    ax.set_title("Customer segments (RFM + K-Means)")
    ax.set_ylabel("Total spend GBP (log scale)")
    save(fig, "customer_segments.png")


if __name__ == "__main__":
    main()
