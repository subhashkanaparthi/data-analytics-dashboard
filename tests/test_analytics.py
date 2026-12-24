import unittest
from app import analytics

class TestAnalytics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = analytics.load_db()
    def test_kpis_consistent(self):
        k = analytics.kpis(self.conn)
        self.assertEqual(k["orders"], 600)
        self.assertGreater(k["revenue"], k["profit"])
        self.assertAlmostEqual(k["avg_order_value"], k["revenue"]/k["orders"], places=1)
        self.assertTrue(0 < k["profit_margin_pct"] < 100)
    def test_months_sorted_12(self):
        m = analytics.revenue_by_month(self.conn)
        self.assertEqual(len(m), 12)
        self.assertEqual([x["month"] for x in m], sorted(x["month"] for x in m))
    def test_category_sums_to_total(self):
        total = analytics.kpis(self.conn)["revenue"]
        s = sum(x["revenue"] for x in analytics.revenue_by_category(self.conn))
        self.assertAlmostEqual(s, total, delta=1.0)
    def test_region_sums_to_total(self):
        total = analytics.kpis(self.conn)["revenue"]
        s = sum(x["revenue"] for x in analytics.revenue_by_region(self.conn))
        self.assertAlmostEqual(s, total, delta=1.0)
    def test_top_products_sorted(self):
        t = analytics.top_products(self.conn, 5)
        self.assertEqual(len(t), 5)
        self.assertEqual([x["revenue"] for x in t],
                         sorted((x["revenue"] for x in t), reverse=True))
    def test_chart_data_shapes(self):
        d = analytics.chart_data(self.conn)
        for series in d.values():
            self.assertEqual(len(series["labels"]), len(series["values"]))
    def test_repeat_rate_range(self):
        self.assertTrue(0 <= analytics.repeat_customer_rate(self.conn) <= 100)
    def test_insights_mention_synthetic(self):
        self.assertTrue(any("synthetic" in i.lower()
                            for i in analytics.insights(self.conn)))

if __name__ == "__main__":
    unittest.main()
