"""End-to-end validation.

Starts a temporary local PostgreSQL (via the pgserver package, so no
server install is needed just to test), loads the star schema with the
same code path used for a real install, runs every query in
sql/03_analysis_queries.sql, and checks the database totals against
the pandas KPIs. Results go to outputs/db_validation.json and
outputs/query_results.md.
"""
import json
import re
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pgserver
from sqlalchemy import create_engine, text

from src.etl import ROOT
from src.load_to_db import load


def split_queries(sql_text: str):
    parts = re.split(r"-- (Q\d+: [^\n]+)", sql_text)
    queries = []
    for i in range(1, len(parts), 2):
        title, body = parts[i], parts[i + 1]
        statement = body.split(";")[0].strip()
        if statement:
            queries.append((title, statement))
    return queries


def main():
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:  # /tmp can be tiny
        server = pgserver.get_server(str(Path(tmp) / "pgdata"))
        uri = server.get_uri().replace("postgresql://", "postgresql+psycopg://")
        engine = create_engine(uri)
        try:
            counts = load(engine)
            with engine.connect() as conn:
                version = conn.execute(text("SELECT version()")).scalar()
                db_revenue = float(conn.execute(
                    text("SELECT SUM(revenue) FROM fact_sales")).scalar())
                db_orders = int(conn.execute(text(
                    "SELECT COUNT(DISTINCT invoice) FROM fact_sales")).scalar())
                orphans = int(conn.execute(text("""
                    SELECT COUNT(*) FROM fact_sales f
                    LEFT JOIN dim_product p ON p.stock_code = f.stock_code
                    WHERE p.stock_code IS NULL""")).scalar())

                queries = split_queries(
                    (ROOT / "sql" / "03_analysis_queries.sql").read_text())
                lines = ["# SQL query results (run on PostgreSQL)\n"]
                for title, statement in queries:
                    rows = conn.execute(text(statement)).fetchall()
                    cols = conn.execute(text(statement)).keys()
                    lines.append(f"\n## {title}\n")
                    lines.append("| " + " | ".join(cols) + " |")
                    lines.append("|" + "---|" * len(cols))
                    for row in rows[:15]:
                        lines.append("| " + " | ".join(
                            "" if v is None else str(v) for v in row) + " |")
                    if len(rows) > 15:
                        lines.append(f"\n({len(rows)} rows total, first 15 shown)")
                (ROOT / "outputs" / "query_results.md").write_text(
                    "\n".join(lines) + "\n")
        finally:
            engine.dispose()
            server.cleanup()

    kpis = json.loads((ROOT / "outputs" / "kpi_summary.json").read_text())
    report = {
        "postgres_version": version.split(",")[0],
        "table_row_counts": counts,
        "db_total_revenue_gbp": round(db_revenue, 2),
        "pandas_total_revenue_gbp": kpis["total_revenue_gbp"],
        "revenue_matches": abs(db_revenue - kpis["total_revenue_gbp"]) < 1.0,
        "db_total_orders": db_orders,
        "pandas_total_orders": kpis["total_orders"],
        "orphan_fact_rows": orphans,
        "queries_run": len(queries),
    }
    (ROOT / "outputs" / "db_validation.json").write_text(
        json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
