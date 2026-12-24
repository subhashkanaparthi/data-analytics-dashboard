"""SQL + Python EDA / KPI pipeline over synthetic sales data.

Portfolio project: data is generated sample data, not real company data.
Uses SQLite (stdlib) so SQL aggregation is real and runnable anywhere;
the same queries port directly to PostgreSQL/BigQuery with minor syntax.
"""
from __future__ import annotations
import csv, sqlite3
from pathlib import Path

DATA = Path(__file__).parent.parent / "data" / "synthetic_sales.csv"

def load_db(path: Path = DATA) -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("""CREATE TABLE sales (order_id TEXT, date TEXT, region TEXT,
        category TEXT, product TEXT, units INT, unit_price REAL,
        revenue REAL, cost REAL, customer_id TEXT)""")
    with open(path, newline="") as f:
        lines = [l for l in f if not l.startswith("#")]
    rows = list(csv.DictReader(lines))
    conn.executemany(
        "INSERT INTO sales VALUES (:order_id,:date,:region,:category,:product,"
        ":units,:unit_price,:revenue,:cost,:customer_id)",
        [{**r, "units": int(r["units"]), "unit_price": float(r["unit_price"]),
          "revenue": float(r["revenue"]), "cost": float(r["cost"])} for r in rows])
    return conn

def _rows(conn, sql):
    return [dict(r) for r in conn.execute(sql)]

def kpis(conn) -> dict:
    r = dict(conn.execute("""SELECT COUNT(*) orders, SUM(revenue) revenue,
        SUM(revenue-cost) profit, SUM(units) units,
        COUNT(DISTINCT customer_id) customers FROM sales""").fetchone())
    r["avg_order_value"] = round(r["revenue"] / r["orders"], 2)
    r["profit_margin_pct"] = round(100 * r["profit"] / r["revenue"], 2)
    r["revenue_per_customer"] = round(r["revenue"] / r["customers"], 2)
    for k in ("revenue", "profit"):
        r[k] = round(r[k], 2)
    return r

def revenue_by_month(conn):
    return _rows(conn, """SELECT substr(date,1,7) month, ROUND(SUM(revenue),2) revenue,
        COUNT(*) orders FROM sales GROUP BY month ORDER BY month""")

def revenue_by_category(conn):
    return _rows(conn, """SELECT category, ROUND(SUM(revenue),2) revenue,
        ROUND(SUM(revenue-cost),2) profit, COUNT(*) orders FROM sales
        GROUP BY category ORDER BY revenue DESC""")

def revenue_by_region(conn):
    return _rows(conn, """SELECT region, ROUND(SUM(revenue),2) revenue,
        COUNT(*) orders, COUNT(DISTINCT customer_id) customers FROM sales
        GROUP BY region ORDER BY revenue DESC""")

def top_products(conn, limit=5):
    return _rows(conn, f"""SELECT product, category, ROUND(SUM(revenue),2) revenue,
        SUM(units) units FROM sales GROUP BY product, category
        ORDER BY revenue DESC LIMIT {int(limit)}""")

def repeat_customer_rate(conn) -> float:
    r = conn.execute("""SELECT COUNT(*) total,
        SUM(CASE WHEN n>1 THEN 1 ELSE 0 END) repeat FROM
        (SELECT customer_id, COUNT(*) n FROM sales GROUP BY customer_id)""").fetchone()
    return round(100 * (r[1] or 0) / r[0], 2) if r[0] else 0.0

def chart_data(conn) -> dict:
    """Chart-ready JSON consumed by static/dashboard.html (Chart.js)."""
    m, c, rg = revenue_by_month(conn), revenue_by_category(conn), revenue_by_region(conn)
    return {
        "revenue_by_month": {"labels": [x["month"] for x in m],
                             "values": [x["revenue"] for x in m]},
        "revenue_by_category": {"labels": [x["category"] for x in c],
                                "values": [x["revenue"] for x in c]},
        "profit_by_category": {"labels": [x["category"] for x in c],
                               "values": [x["profit"] for x in c]},
        "revenue_by_region": {"labels": [x["region"] for x in rg],
                              "values": [x["revenue"] for x in rg]},
        "orders_by_month": {"labels": [x["month"] for x in m],
                            "values": [x["orders"] for x in m]},
    }

def insights(conn) -> list[str]:
    k, c, rg, m = kpis(conn), revenue_by_category(conn), revenue_by_region(conn), revenue_by_month(conn)
    best_month = max(m, key=lambda x: x["revenue"])
    return [
        f"Total revenue {k['revenue']:,.0f} across {k['orders']} orders; "
        f"average order value {k['avg_order_value']:,.2f}.",
        f"Top category: {c[0]['category']} ({c[0]['revenue']:,.0f} revenue).",
        f"Top region: {rg[0]['region']} ({rg[0]['revenue']:,.0f} revenue).",
        f"Best month: {best_month['month']} ({best_month['revenue']:,.0f}).",
        f"Profit margin {k['profit_margin_pct']}%; repeat-customer rate "
        f"{repeat_customer_rate(conn)}%.",
        "Note: synthetic portfolio data — patterns illustrate the pipeline, "
        "not real business performance.",
    ]
