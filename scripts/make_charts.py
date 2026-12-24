"""Generate PNG charts with matplotlib into charts/ (for README/reports).

Usage: python scripts/make_charts.py
Portfolio project on synthetic data.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from app import analytics

OUT = Path(__file__).parent.parent / "charts"
OUT.mkdir(exist_ok=True)
conn = analytics.load_db()
data = analytics.chart_data(conn)

def bar(key, title, fname, color="#2563eb"):
    s = data[key]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(s["labels"], s["values"], color=color)
    ax.set_title(title); ax.tick_params(axis="x", rotation=30)
    fig.tight_layout(); fig.savefig(OUT / fname, dpi=150); plt.close(fig)

s = data["revenue_by_month"]
fig, ax = plt.subplots(figsize=(9, 4))
ax.plot(s["labels"], s["values"], marker="o", color="#0ea5e9")
ax.set_title("Revenue by Month (synthetic data)")
ax.tick_params(axis="x", rotation=30); fig.tight_layout()
fig.savefig(OUT / "revenue_by_month.png", dpi=150); plt.close(fig)

bar("revenue_by_category", "Revenue by Category (synthetic data)", "revenue_by_category.png")
bar("profit_by_category", "Profit by Category (synthetic data)", "profit_by_category.png", "#059669")
bar("revenue_by_region", "Revenue by Region (synthetic data)", "revenue_by_region.png", "#7c3aed")
print(f"Wrote 4 charts to {OUT}")
