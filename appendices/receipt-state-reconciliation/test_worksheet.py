import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from worksheet import CASES, arrange, read_evidence


class EvidenceTests(unittest.TestCase):
    def test_independent_observer_matrix(self):
        for state, receipt_id, available, expected in CASES:
            with self.subTest(state=state, receipt=receipt_id, available=available):
                with tempfile.TemporaryDirectory() as work:
                    args = arrange(Path(work), state, receipt_id, available)
                    self.assertEqual(read_evidence(*args), expected)

    def test_unrelated_receipt_does_not_count(self):
        with tempfile.TemporaryDirectory() as work:
            args = arrange(Path(work), "done", "op-unrelated")
            self.assertEqual(read_evidence(*args), ("changed", "missing"))

    def test_wrong_schema_means_unknown_not_missing(self):
        with tempfile.TemporaryDirectory() as work:
            target, receipts = arrange(Path(work), "queued", None, False)
            with closing(sqlite3.connect(receipts)) as connection, connection:
                connection.execute("CREATE TABLE unrelated (id TEXT PRIMARY KEY)")
            self.assertEqual(read_evidence(target, receipts), ("unchanged", "unknown"))

    def test_missing_observers_do_not_create_databases(self):
        with tempfile.TemporaryDirectory() as work:
            target, receipts = arrange(Path(work), None, None, False)
            self.assertEqual(read_evidence(target, receipts), ("unknown", "unknown"))
            self.assertFalse(target.exists())
            self.assertFalse(receipts.exists())


if __name__ == "__main__":
    unittest.main()
