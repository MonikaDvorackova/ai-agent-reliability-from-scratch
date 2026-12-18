from contextlib import closing
import sqlite3
import unittest

from agent_reliability.advanced import (
    coverage_demo, reconcile, record_operation, retry_demo, score_decisions,
)
from agent_reliability.course import demo


class AdvancedTests(unittest.TestCase):
    def test_retry_after_commit_and_connection_reopen(self):
        self.assertEqual(retry_demo(), {"first": "no_reply", "retry": "already_applied",
                                        "effects": 1, "total": 5})

    def test_same_id_cannot_be_rebound(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE operations (id TEXT PRIMARY KEY NOT NULL, amount INTEGER)")
            record_operation(db, "id", 1)
            with self.assertRaisesRegex(ValueError, "different payload"):
                record_operation(db, "id", 2)
            self.assertEqual(db.execute("SELECT * FROM operations").fetchall(), [("id", 1)])

    def test_reconciles_partial_separately_from_unknown(self):
        self.assertEqual(reconcile()["status"], "complete")
        self.assertEqual(reconcile(stop_after_first=True),
                         {"status": "partial", "observed": ["ticket_closed"],
                          "missing": ["receipt_recorded"]})
        self.assertEqual(reconcile(stop_after_first=True, observation_available=False),
                         {"status": "unknown", "observed": None, "missing": None})

    def test_evaluation_has_coverage_and_explicit_claim_denominator(self):
        result = coverage_demo()
        self.assertEqual(result["conservative"]["coverage"], 0.5)
        self.assertEqual(result["conservative"]["accuracy_when_decided"], 1.0)
        self.assertEqual(result["optimistic"]["coverage"], 1.0)
        self.assertEqual(result["optimistic"]["accuracy_when_decided"], 0.75)
        self.assertEqual(result["optimistic"]["false_share_of_success_claims"], 1 / 3)

    def test_undefined_metrics_are_not_zero_or_perfect(self):
        result = score_decisions([(True, None), (False, None)])
        self.assertEqual(result["coverage"], 0.0)
        self.assertIsNone(result["accuracy_when_decided"])
        self.assertIsNone(result["false_share_of_success_claims"])
        with self.assertRaises(ValueError):
            score_decisions([])

    def test_labs_are_connected_to_course(self):
        self.assertEqual(demo("retry"), retry_demo())
        self.assertEqual(demo("partial")["interrupted"]["status"], "partial")
        self.assertEqual(demo("coverage"), coverage_demo())
