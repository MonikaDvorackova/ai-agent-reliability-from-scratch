from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from agent_reliability.course import demo, evaluate_summary, replay, write_evidence


class CourseTests(unittest.TestCase):
    def test_approval_is_not_execution(self):
        self.assertEqual(demo("approval"), {"tool_success": True, "outcome": "not_verified"})

    def test_replay_does_not_repeat_a_write_and_checks_checkpoint(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "trace.jsonl"
            head = write_evidence(path, ["blocked", "unknown"])
            before = path.read_bytes()
            self.assertEqual(replay(path, head), {"blocked": 1, "unknown": 1})
            self.assertEqual(path.read_bytes(), before)
            path.write_bytes(before.splitlines(keepends=True)[0])
            with self.assertRaisesRegex(ValueError, "checkpoint mismatch"):
                replay(path, head)

    def test_edit_is_detected(self):
        self.assertTrue(demo("evidence")["edited_record_detected"])

    def test_summary_has_explicit_denominators(self):
        summary = evaluate_summary()
        self.assertEqual((summary["fixtures"], summary["correct"], summary["known_outcomes"]),
                         (8, 8, 7))
        self.assertEqual((summary["verified"], summary["unknown"],
                          summary["return_only_false_successes"]), (2, 1, 3))

    def test_core_lab_is_not_claimed_as_runtime_integration(self):
        result = demo("core")
        self.assertTrue(result["synthetic"])
        self.assertFalse(result["core_called"])
        self.assertFalse(result["effect_proven_by_signed_receipt_alone"])
