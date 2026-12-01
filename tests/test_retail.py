import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

import pandas as pd

from retail import ROOT, load, run


class RetailTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.output = Path(cls.temporary.name)
        cls.metrics = run(cls.output)

    def test_etl_sql_and_revenue_reconcile(self):
        output = self.output
        with sqlite3.connect(output / "retail.sqlite") as conn:
            self.assertEqual(conn.execute("PRAGMA integrity_check").fetchone(), ("ok",))
            self.assertEqual(conn.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(conn.execute("SELECT count(*) FROM orders").fetchone()[0], len(pd.read_csv(output / "orders.csv")))
            for query in (ROOT / "sql/analysis.sql").read_text().split(";"):
                if query.strip():
                    self.assertTrue(conn.execute(query).fetchall())
        daily = pd.read_csv(output / "daily.csv")
        self.assertEqual(daily.orders.sum(), self.metrics["orders"])
        self.assertAlmostEqual(daily.revenue_cents.sum()/100, self.metrics["revenue"])
        breakdown = pd.read_csv(output / "sales_breakdown.csv")
        self.assertEqual(breakdown.revenue_cents.sum(), daily.revenue_cents.sum())

    def test_invalid_reload_preserves_database(self):
        output = self.output
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder)
            (bad / "customers.csv").write_bytes((output / "customers.csv").read_bytes())
            orders = pd.read_csv(output / "orders.csv").head(2)
            orders.loc[0, "customer_id"] = 99999
            orders.to_csv(bad / "orders.csv", index=False)
            db = output / "retail.sqlite"
            original = db.read_bytes()
            with self.assertRaises(sqlite3.IntegrityError):
                load(bad, db)
            self.assertEqual(original, db.read_bytes())

    def test_forecast_and_statistics(self):
        rows = pd.read_csv(self.output / "forecast.csv", parse_dates=["day"])
        self.assertEqual(len(rows), 28)
        self.assertEqual(rows.day.min(), pd.Timestamp("2026-01-01"))
        self.assertTrue(((rows.low <= rows.estimate) & (rows.estimate <= rows.high)).all())
        self.assertEqual(self.metrics["evaluation_days"], 84)
        folds = self.metrics["forecast_folds"]
        self.assertEqual(len(folds), 3)
        self.assertAlmostEqual(sum(fold["model_mae"] for fold in folds)/3, self.metrics["model_mae"])
        stats = self.metrics["statistics"]
        self.assertEqual(stats["weekly_pairs"], 156)
        low, high = stats["block_bootstrap_95_ci"]
        self.assertLess(low, stats["weekend_difference"])
        self.assertGreater(high, stats["weekend_difference"])

    def test_anomalies_segments_and_report(self):
        alerts = pd.read_csv(self.output / "alerts.csv")
        truth = pd.read_csv(self.output / "injected_anomalies.csv")
        positives = alerts.id.isin(truth.id).sum()
        self.assertTrue(alerts.day.str[:10].gt("2025-10-02").all())
        self.assertEqual(len(alerts), self.metrics["alert_count"])
        self.assertAlmostEqual(positives / len(alerts), self.metrics["anomaly_precision"])
        self.assertAlmostEqual(positives / self.metrics["anomaly_test_positives"], self.metrics["anomaly_recall"])
        segments = pd.read_csv(self.output / "customer_segments.csv")
        profiles = pd.read_csv(self.output / "segment_profiles.csv")
        self.assertTrue(segments.customer_id.is_unique)
        self.assertEqual(len(profiles), 4)
        self.assertEqual(profiles.customers.sum(), len(segments))
        self.assertTrue(0 < self.metrics["silhouette"] < 1)
        self.assertIn("synthetic data", (self.output / "executive_report.md").read_text())
        self.assertEqual(json.loads((self.output / "metrics.json").read_text()), self.metrics)
