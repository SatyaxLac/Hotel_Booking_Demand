"""Automated Software Quality Assurance (SQA) tests for data, SQL, and KPIs."""

from __future__ import annotations

import json
import sqlite3
import unittest

import pandas as pd

from src.build_database import build_sqlite_database, run_analysis_queries
from src.cancellation_model import DEFAULT_METRICS_PATH, LEAKAGE_COLUMNS, train_and_evaluate
from src.data_cleaning import DEFAULT_RAW_PATH, clean_hotel_bookings
from src.eda_visualizations import DEFAULT_FIGURES_DIR


class TestHotelBookingPipeline(unittest.TestCase):
    """Validate data quality rules, financial identities, and SQL reconciliation."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.df_raw = pd.read_csv(DEFAULT_RAW_PATH)
        cls.df_clean, cls.audit = clean_hotel_bookings(cls.df_raw)
        cls.db_path = build_sqlite_database()

    def test_cleaning_row_counts_and_exclusions(self) -> None:
        self.assertEqual(self.audit["raw_rows"], 119390)
        self.assertEqual(self.audit["rows_removed_zero_guests"], 180)
        self.assertEqual(self.audit["rows_removed_negative_adr"], 1)
        self.assertEqual(self.audit["rows_removed_extreme_adr_gt_1000"], 1)
        self.assertEqual(self.audit["rows_removed_total"], 182)
        self.assertEqual(len(self.df_clean), 119208)

    def test_zero_missing_values_after_cleaning(self) -> None:
        self.assertEqual(int(self.df_clean.isnull().sum().sum()), 0)

    def test_domain_value_constraints(self) -> None:
        self.assertTrue((self.df_clean["total_guests"] > 0).all())
        self.assertTrue((self.df_clean["adr"] >= 0).all())
        self.assertTrue((self.df_clean["adr"] <= 1000).all())
        self.assertTrue((self.df_clean["total_nights"] >= 0).all())
        self.assertNotIn("Undefined", set(self.df_clean["meal"].unique()))

    def test_revenue_accounting_identity(self) -> None:
        diff = (
            self.df_clean["estimated_revenue"]
            - (self.df_clean["realized_revenue"] + self.df_clean["revenue_lost_to_cancellation"])
        ).abs()
        self.assertTrue((diff < 1e-6).all())

    def test_cancellation_status_consistency(self) -> None:
        checked_out = self.df_clean.loc[self.df_clean["is_canceled"] == 0, "reservation_status"].unique()
        canceled = set(self.df_clean.loc[self.df_clean["is_canceled"] == 1, "reservation_status"].unique())
        self.assertEqual(list(checked_out), ["Check-Out"])
        self.assertEqual(canceled, {"Canceled", "No-Show"})

    def test_sqlite_reconciliation_and_queries(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            sql_count = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
            sql_realized = conn.execute("SELECT ROUND(SUM(realized_revenue), 2) FROM bookings").fetchone()[0]
            sql_lost = conn.execute("SELECT ROUND(SUM(revenue_lost_to_cancellation), 2) FROM bookings").fetchone()[0]

        self.assertEqual(sql_count, len(self.df_clean))
        self.assertAlmostEqual(sql_realized, round(float(self.df_clean["realized_revenue"].sum()), 2), places=2)
        self.assertAlmostEqual(sql_lost, round(float(self.df_clean["revenue_lost_to_cancellation"].sum()), 2), places=2)

        results = run_analysis_queries(self.db_path)
        self.assertEqual(len(results), 12)
        for name, df_q in results:
            self.assertGreater(len(df_q), 0, f"Query {name} returned zero rows")

    def test_generated_figures_exist(self) -> None:
        expected = [
            "00_executive_dashboard.png",
            "01_seasonality_demand_and_adr.png",
            "02_market_segment_revenue_vs_risk.png",
            "03_cancellation_drivers_lead_time_and_requests.png",
            "04_top_countries_performance.png",
            "05_stay_patterns_weekday_vs_weekend.png",
            "06_cancellation_model_drivers.png",
        ]
        for fname in expected:
            fpath = DEFAULT_FIGURES_DIR / fname
            self.assertTrue(fpath.exists(), f"Missing figure: {fpath}")
            self.assertGreater(fpath.stat().st_size, 10_000, f"Figure too small: {fpath}")

    def test_cancellation_model_leakage_free_and_accurate(self) -> None:
        metrics = train_and_evaluate()
        self.assertTrue(DEFAULT_METRICS_PATH.exists())
        saved = json.loads(DEFAULT_METRICS_PATH.read_text(encoding="utf-8"))
        self.assertEqual(metrics["roc_auc"], saved["roc_auc"])
        self.assertFalse(set(metrics["features_used"]) & set(LEAKAGE_COLUMNS))
        self.assertGreaterEqual(metrics["roc_auc"], 0.80)
        self.assertGreaterEqual(metrics["top_decile_lift"], 2.0)


if __name__ == "__main__":
    unittest.main()
