import pandas as pd

from src.etl import build_star_schema, clean_transactions


def small_raw():
    return pd.DataFrame({
        "Invoice": ["100", "100", "C101", "102", "103", "103"],
        "StockCode": ["85123A", "71053", "85123A", "POST", "85123A", "85123A"],
        "Description": ["MUG", "LAMP", "MUG", "POSTAGE", None, None],
        "Quantity": [6, 6, -6, 1, 2, 2],
        "InvoiceDate": pd.to_datetime(
            ["2011-01-01", "2011-01-01", "2011-01-02",
             "2011-01-03", "2011-01-04", "2011-01-04"]),
        "Price": [2.55, 3.39, 2.55, 18.0, 2.55, 2.55],
        "Customer ID": [17850.0, 17850.0, 17850.0, 17850.0, None, None],
        "Country": ["United Kingdom"] * 6,
        "source_sheet": ["test"] * 6,
    })


def test_cleaning_counts():
    cleaned, report = clean_transactions(small_raw())
    assert report["raw_rows"] == 6
    assert report["duplicate_rows_dropped"] == 1
    assert report["cancellation_rows"] == 1
    assert report["non_product_rows"] == 1
    # valid sales: first two rows + the deduplicated guest row
    assert report["valid_sale_rows"] == 3
    assert cleaned.loc[cleaned["is_valid_sale"], "revenue"].sum() > 0


def test_star_schema_foreign_keys_line_up():
    cleaned, _ = clean_transactions(small_raw())
    tables = build_star_schema(cleaned)
    fact = tables["fact_sales"]
    assert set(fact["stock_code"]) <= set(tables["dim_product"]["stock_code"])
    assert set(fact["country"]) <= set(tables["dim_country"]["country"])
    known = fact["customer_id"].dropna()
    assert set(known) <= set(tables["dim_customer"]["customer_id"])
    assert (fact["quantity"] > 0).all()
    assert (fact["unit_price"] > 0).all()
