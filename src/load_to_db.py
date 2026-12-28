"""Load the star schema into PostgreSQL.

Settings come from a .env file in the project root (copy .env.example
to .env and fill in the PostgreSQL password you set during install).
If DATABASE_URL is set it wins over the individual DB_* values.

Usage:
    python -m src.load_to_db
"""
import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from src.etl import ROOT, build_star_schema, load_cleaned

load_dotenv(ROOT / ".env")


def database_url() -> str:
    url = os.environ.get("DATABASE_URL")
    if url:
        return url
    host = os.environ.get("DB_HOST", "localhost")
    port = os.environ.get("DB_PORT", "5432")
    name = os.environ.get("DB_NAME", "supplychainiq")
    user = os.environ.get("DB_USER", "postgres")
    password = os.environ.get("DB_PASSWORD", "postgres")
    return f"postgresql+psycopg://{user}:{password}@{host}:{port}/{name}"


def load(engine=None) -> dict:
    """Create tables from sql/01_schema.sql + views, then load the data."""
    if engine is None:
        engine = create_engine(database_url())
    tables = build_star_schema(load_cleaned())

    schema_sql = (ROOT / "sql" / "01_schema.sql").read_text()
    views_sql = (ROOT / "sql" / "02_views.sql").read_text()

    with engine.begin() as conn:
        for statement in schema_sql.split(";"):
            if statement.strip():
                conn.execute(text(statement))

    # Dimensions first so foreign keys in fact_sales are satisfied.
    # COPY in chunks is much faster than row-by-row inserts for the
    # 1M-row fact table, and keeps memory low.
    import csv
    import io
    for name in ["dim_country", "dim_customer", "dim_product",
                 "dim_date", "fact_sales"]:
        table = tables[name]
        cols = ", ".join(table.columns)
        for start in range(0, len(table), 100_000):
            chunk = table.iloc[start:start + 100_000]
            buffer = io.StringIO()
            writer = csv.writer(buffer)
            for row in chunk.itertuples(index=False):
                writer.writerow(["" if v is None else v for v in row])
            with engine.begin() as conn:
                cursor = conn.connection.dbapi_connection.cursor()
                with cursor.copy(
                        f"COPY {name} ({cols}) FROM STDIN "
                        "WITH (FORMAT csv, NULL '')") as copy:
                    copy.write(buffer.getvalue())
        print(f"loaded {name}: {len(table):,} rows")

    with engine.begin() as conn:
        for statement in views_sql.split(";"):
            if statement.strip():
                conn.execute(text(statement))
    return {name: int(len(t)) for name, t in tables.items()}


if __name__ == "__main__":
    counts = load()
    print("Done:", counts)
