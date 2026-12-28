"""ETL for SupplyChainIQ.

Dataset: Online Retail II from the UCI Machine Learning Repository.
Real transactions from a UK online gift retailer, Dec 2009 to Dec 2011.
Source: https://archive.ics.uci.edu/dataset/502/online+retail+ii
Licence: CC BY 4.0 (see docs/data-dictionary.md).
"""
import io
import json
import zipfile
from pathlib import Path

import pandas as pd
import requests

DATASET_URL = "https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip"
ROOT = Path(__file__).resolve().parents[1]
RAW_ZIP = ROOT / "data" / "raw" / "online_retail_ii.zip"
CLEANED_CSV = ROOT / "data" / "processed" / "cleaned_transactions.csv.gz"

# Stock codes that are charges/services, not products (postage, fees, manual entries).
NON_PRODUCT_CODES = {
    "POST", "DOT", "M", "D", "S", "BANK CHARGES", "AMAZONFEE", "CRUK",
    "PADS", "B", "ADJUST", "ADJUST2",
}


def download_dataset(dest: Path = RAW_ZIP) -> Path:
    """Download the raw zip from UCI if it is not already there."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 1_000_000:
        print(f"Raw file already present: {dest}")
        return dest
    print(f"Downloading {DATASET_URL} ...")
    with requests.get(DATASET_URL, stream=True, timeout=300) as r:
        r.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in r.iter_content(chunk_size=1 << 20):
                f.write(chunk)
    print(f"Saved {dest} ({dest.stat().st_size / 1e6:.1f} MB)")
    return dest


def load_raw(path: Path = RAW_ZIP) -> pd.DataFrame:
    """Read both sheets of the Excel file and stack them."""
    if path.suffix == ".zip":
        with zipfile.ZipFile(path) as z:
            name = [n for n in z.namelist() if n.endswith(".xlsx")][0]
            data = io.BytesIO(z.read(name))
    else:
        data = path
    sheets = pd.read_excel(data, sheet_name=None, engine="openpyxl")
    frames = []
    for sheet, df in sheets.items():
        df = df.copy()
        df["source_sheet"] = sheet
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def clean_transactions(raw: pd.DataFrame):
    """Clean the raw transactions. Returns (cleaned_df, report_dict).

    Rules (each step is counted in the report):
    - standardise column names and types
    - drop exact duplicate rows
    - flag cancellation invoices (invoice number starts with 'C')
    - a row is a valid sale when it is not a cancellation, quantity > 0,
      price > 0 and the stock code is a real product
    - missing descriptions become 'UNKNOWN'; missing customer ids are kept
      (guest checkouts) but excluded later from customer-level analysis
    - extreme quantities/prices are flagged as outliers, not deleted,
      because this is wholesale data and bulk orders are real
    """
    report = {"raw_rows": int(len(raw))}
    df = raw.rename(columns={
        "Invoice": "invoice", "StockCode": "stock_code",
        "Description": "description", "Quantity": "quantity",
        "InvoiceDate": "invoice_date", "Price": "unit_price",
        "Customer ID": "customer_id", "Country": "country",
    }).copy()

    df["invoice"] = df["invoice"].astype(str).str.strip()
    df["stock_code"] = df["stock_code"].astype(str).str.strip().str.upper()
    df["description"] = df["description"].astype("string").str.strip()
    df["country"] = df["country"].astype(str).str.strip()
    df["invoice_date"] = pd.to_datetime(df["invoice_date"])
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")
    df["unit_price"] = pd.to_numeric(df["unit_price"], errors="coerce")
    df["customer_id"] = pd.to_numeric(df["customer_id"], errors="coerce")

    report["missing_description"] = int(df["description"].isna().sum())
    report["missing_customer_id"] = int(df["customer_id"].isna().sum())
    df["description"] = df["description"].fillna("UNKNOWN")

    before = len(df)
    df = df.drop_duplicates(
        subset=["invoice", "stock_code", "description", "quantity",
                "invoice_date", "unit_price", "customer_id", "country"]
    ).reset_index(drop=True)
    report["duplicate_rows_dropped"] = int(before - len(df))

    df["is_cancellation"] = df["invoice"].str.startswith("C")
    df["is_product"] = (
        df["stock_code"].str.match(r"^\d{5}")
        & ~df["stock_code"].isin(NON_PRODUCT_CODES)
    )
    df["revenue"] = df["quantity"] * df["unit_price"]

    report["cancellation_rows"] = int(df["is_cancellation"].sum())
    report["non_product_rows"] = int((~df["is_product"]).sum())
    report["quantity_le_zero_rows"] = int((df["quantity"] <= 0).sum())
    report["price_le_zero_rows"] = int((df["unit_price"] <= 0).sum())

    df["is_valid_sale"] = (
        ~df["is_cancellation"] & df["is_product"]
        & (df["quantity"] > 0) & (df["unit_price"] > 0)
    )
    report["valid_sale_rows"] = int(df["is_valid_sale"].sum())
    report["cleaned_rows"] = int(len(df))

    df["date"] = df["invoice_date"].dt.date
    df["year"] = df["invoice_date"].dt.year
    df["month"] = df["invoice_date"].dt.to_period("M").astype(str)
    df["weekday"] = df["invoice_date"].dt.day_name()
    df["hour"] = df["invoice_date"].dt.hour

    sales = df[df["is_valid_sale"]]
    q_hi = sales["quantity"].quantile(0.999)
    p_hi = sales["unit_price"].quantile(0.999)
    df["is_outlier"] = df["is_valid_sale"] & (
        (df["quantity"] > q_hi) | (df["unit_price"] > p_hi)
    )
    report["outlier_rows_flagged"] = int(df["is_outlier"].sum())
    report["date_min"] = str(df["invoice_date"].min())
    report["date_max"] = str(df["invoice_date"].max())
    return df, report


def valid_sales(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["is_valid_sale"]].copy()


def load_cleaned(path: Path = CLEANED_CSV) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["invoice_date"], low_memory=False)
    return df


def build_star_schema(df: pd.DataFrame) -> dict:
    """Build dim/fact tables from valid sales for PostgreSQL / Power BI."""
    sales = valid_sales(df)

    dim_customer = (
        sales.dropna(subset=["customer_id"])
        .groupby("customer_id")
        .agg(country=("country", lambda s: s.mode().iat[0]),
             first_order=("invoice_date", "min"),
             last_order=("invoice_date", "max"))
        .reset_index()
    )
    dim_customer["customer_id"] = dim_customer["customer_id"].astype(int).astype(str)
    dim_customer["first_order"] = pd.to_datetime(dim_customer["first_order"]).dt.date
    dim_customer["last_order"] = pd.to_datetime(dim_customer["last_order"]).dt.date

    dim_product = (
        sales.groupby("stock_code")
        .agg(description=("description", lambda s: s.mode().iat[0]),
             avg_unit_price=("unit_price", "mean"))
        .reset_index()
    )
    dim_product["avg_unit_price"] = dim_product["avg_unit_price"].round(2)

    dates = pd.date_range(sales["invoice_date"].min().normalize(),
                          sales["invoice_date"].max().normalize(), freq="D")
    dim_date = pd.DataFrame({
        "date": dates.date,
        "year": dates.year,
        "month": dates.month,
        "month_name": dates.month_name(),
        "day": dates.day,
        "weekday": dates.day_name(),
        "is_weekend": dates.dayofweek >= 5,
    })

    dim_country = pd.DataFrame({"country": sorted(sales["country"].unique())})

    fact_sales = pd.DataFrame({
        "invoice": sales["invoice"].values,
        "stock_code": sales["stock_code"].values,
        "customer_id": sales["customer_id"].apply(
            lambda x: str(int(x)) if pd.notna(x) else None).values,
        "country": sales["country"].values,
        "date": sales["invoice_date"].dt.date.values,
        "quantity": sales["quantity"].astype(int).values,
        "unit_price": sales["unit_price"].round(2).values,
        "revenue": sales["revenue"].round(2).values,
    })
    return {
        "dim_customer": dim_customer,
        "dim_product": dim_product,
        "dim_date": dim_date,
        "dim_country": dim_country,
        "fact_sales": fact_sales,
    }


def run_etl() -> dict:
    download_dataset()
    raw = load_raw()
    cleaned, report = clean_transactions(raw)

    CLEANED_CSV.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(CLEANED_CSV, index=False, compression="gzip")

    sample_dir = ROOT / "data" / "sample"
    sample_dir.mkdir(parents=True, exist_ok=True)
    cleaned.head(1000).to_csv(sample_dir / "cleaned_sample.csv", index=False)

    tables = build_star_schema(cleaned)
    for name, table in tables.items():
        table.head(1000).to_csv(sample_dir / f"{name}_sample.csv", index=False)
        report[f"{name}_rows"] = int(len(table))

    out = ROOT / "outputs"
    out.mkdir(exist_ok=True)
    with open(out / "cleaning_report.json", "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    run_etl()
