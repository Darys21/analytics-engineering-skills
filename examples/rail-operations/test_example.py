#!/usr/bin/env python3
"""Tests for the rail-operations example (stdlib unittest only).

Run from the repository root or this folder:
    python3 -m unittest discover -s examples/rail-operations -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_example


class RailOperationsExampleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn, cls.source_counts = run_example.build_database()
        cls.results = run_example.collect_results(cls.conn, cls.source_counts)

    def test_source_row_counts(self):
        self.assertEqual(self.source_counts["raw_train_movements"], 77)
        self.assertEqual(self.source_counts["raw_stations"], 6)
        self.assertEqual(self.source_counts["raw_locomotives"], 8)

    def test_reconciliation_is_exact(self):
        for name, expected, actual in self.results["reconciliation"]:
            with self.subTest(check=name):
                self.assertEqual(expected, actual)

    def test_quarantine_covers_each_dirty_rule(self):
        reasons = {
            row["movement_id"]: row["quarantine_reason"]
            for row in self.results["quarantine"]
        }
        self.assertEqual(
            reasons,
            {
                "MVT-0001": "duplicate_movement_id",
                "MVT-9001": "orphan_station_code",
                "MVT-9002": "orphan_locomotive_id",
                "MVT-9003": "negative_delay",
                "MVT-9004": "invalid_service_date",
            },
        )

    def test_fact_grain_is_one_row_per_movement(self):
        duplicates = run_example.scalar(
            self.conn,
            "select count(*) from ("
            "select movement_id from fact_train_movement "
            "group by movement_id having count(*) > 1)",
        )
        self.assertEqual(duplicates, 0)

    def test_kpis_match_expected_values(self):
        kpi = self.results["kpi"]
        self.assertEqual(kpi["valid_movements"], 72)
        self.assertEqual(kpi["total_delay_minutes"], 1005)
        self.assertEqual(kpi["avg_delay_minutes"], 13.96)
        self.assertEqual(kpi["on_time_movements"], 38)
        self.assertEqual(kpi["on_time_pct"], 52.8)
        self.assertEqual(kpi["max_delay_minutes"], 74)

    def test_delay_by_cause_sums_to_total(self):
        by_cause = self.results["delay_by_cause"]
        self.assertEqual(
            sum(row["delay_minutes"] for row in by_cause),
            self.results["kpi"]["total_delay_minutes"],
        )
        self.assertEqual(by_cause[0]["cause_code"], "TRACTION")
        self.assertEqual(by_cause[0]["delay_minutes"], 322)

    def test_main_returns_zero(self):
        self.assertEqual(run_example.main(), 0)


if __name__ == "__main__":
    unittest.main()
