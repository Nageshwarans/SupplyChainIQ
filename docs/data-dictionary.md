# Data dictionary

## Source

- Dataset: **Online Retail II**, UCI Machine Learning Repository
- URL: https://archive.ics.uci.edu/dataset/502/online+retail+ii
- Download used by the code: https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip
- Licence: CC BY 4.0. Citation: Chen, D. (2015). Online Retail II [Dataset].
  UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- What it is: real transactions from a UK-based online retailer selling
  giftware, mostly to wholesale customers. 1 Dec 2009 to 9 Dec 2011.
  Two Excel sheets (2009-2010 and 2010-2011), 1,067,371 rows in total.
- Money values are in GBP. December 2009 and December 2011 are partial
  months (data starts 1 Dec, ends 9 Dec), so month comparisons need care.

## Raw columns

| Column | Meaning |
|---|---|
| Invoice | Invoice number. Starts with `C` for a cancellation. |
| StockCode | Product code. Some codes are not products (POST, BANK CHARGES, M = manual, etc.). |
| Description | Product name. 4,382 rows missing. |
| Quantity | Units on this line. Negative on cancellations/returns. |
| InvoiceDate | Date and time of the invoice. |
| Price | Unit price in GBP. Some rows are 0 or negative (adjustments). |
| Customer ID | Customer number. 243,007 rows missing (guest checkout). |
| Country | Customer country. 43 countries, UK is the biggest. |

## Cleaned columns added by the ETL

| Column | Meaning |
|---|---|
| revenue | quantity x unit_price |
| is_cancellation | invoice starts with `C` |
| is_product | stock code starts with 5 digits and is not a charge/service code |
| is_valid_sale | not cancelled, is_product, quantity > 0, price > 0 |
| is_outlier | valid sale with quantity or price above the 99.9th percentile (flagged, kept) |
| date / year / month / weekday / hour | date parts from invoice_date |
| source_sheet | which Excel sheet the row came from |

## Cleaning results (actual run, see outputs/cleaning_report.json)

- Raw rows: 1,067,371
- Exact duplicates dropped: 34,335
- Cleaned rows kept: 1,033,036
- Cancellation rows: 19,104 (17,914 of them product lines)
- Non-product rows: 5,980
- Valid sale rows: 1,003,214
- Outlier rows flagged: 1,914

## Star schema tables

- `fact_sales` (1,003,214 rows): invoice, stock_code, customer_id
  (null for guest checkout), country, date, quantity, unit_price, revenue.
- `dim_customer` (5,852): customer_id, main country, first/last order date.
- `dim_product` (4,707): stock_code, description, average unit price.
- `dim_date` (739): one row per day with year/month/weekday parts.
- `dim_country` (43): country list.
