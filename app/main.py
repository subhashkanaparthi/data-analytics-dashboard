"""FastAPI analytics dashboard. Portfolio project, synthetic data."""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from app import analytics

conn = analytics.load_db()
app = FastAPI(title="Data Analytics Dashboard (portfolio)")
STATIC = Path(__file__).parent.parent / "static" / "dashboard.html"

@app.get("/")
def dashboard():
    return FileResponse(STATIC)

@app.get("/health")
def health():
    return {"status": "ok", "data": "synthetic portfolio sample"}

@app.get("/api/kpis")
def kpis():
    return {**analytics.kpis(conn),
            "repeat_customer_rate_pct": analytics.repeat_customer_rate(conn)}

@app.get("/api/charts")
def charts():
    return analytics.chart_data(conn)

@app.get("/api/revenue-by-month")
def by_month():
    return analytics.revenue_by_month(conn)

@app.get("/api/revenue-by-category")
def by_category():
    return analytics.revenue_by_category(conn)

@app.get("/api/revenue-by-region")
def by_region():
    return analytics.revenue_by_region(conn)

@app.get("/api/top-products")
def top():
    return analytics.top_products(conn)

@app.get("/api/insights")
def insights():
    return {"insights": analytics.insights(conn)}
