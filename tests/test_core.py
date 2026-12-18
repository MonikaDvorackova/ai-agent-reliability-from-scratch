import unittest
from agent_reliability.core import Action, Approval, MemoryStore, Outcome, run
from agent_reliability.benchmark import evaluate

class ReliabilityTest(unittest.TestCase):
    def setUp(self):
        self.action = Action("a", "ticket", "closed")
        self.approval = Approval(self.action.digest(), True)

    def test_normal(self):
        self.assertEqual(run(self.action, self.approval, MemoryStore()).outcome, Outcome.VERIFIED)

    def test_noop(self):
        result = run(self.action, self.approval, MemoryStore("no_op"))
        self.assertTrue(result.tool_reported_success)
        self.assertEqual(result.outcome, Outcome.NOT_VERIFIED)

    def test_wrong_value(self):
        self.assertEqual(run(self.action, self.approval, MemoryStore("wrong_value")).outcome, Outcome.NOT_VERIFIED)

    def test_unavailable_observer(self):
        self.assertEqual(run(self.action, self.approval, MemoryStore("read_failure")).outcome, Outcome.UNKNOWN)

    def test_error_after_write(self):
        result = run(self.action, self.approval, MemoryStore("raise_after_write"))
        self.assertFalse(result.tool_reported_success)
        self.assertEqual(result.outcome, Outcome.VERIFIED)

    def test_denial_and_tampering(self):
        for action, approval in [(self.action, Approval(self.action.digest(), False)),
                                 (Action("a", "ticket", "other"), self.approval),
                                 (Action("b", "ticket", "closed"), self.approval),
                                 (Action("a", "other", "closed"), self.approval)]:
            with self.subTest(action=action, approval=approval):
                store = MemoryStore()
                self.assertEqual(run(action, approval, store).outcome, Outcome.BLOCKED)
                self.assertEqual(store.write_calls, 0)

    def test_already_satisfied(self):
        store = MemoryStore()
        store.values["ticket"] = "closed"
        self.assertEqual(run(self.action, self.approval, store).outcome, Outcome.ALREADY_SATISFIED)
        self.assertEqual(store.write_calls, 0)

    def test_frozen_benchmark(self):
        report = evaluate()
        self.assertEqual(report["correct_outcomes"], 8)
        self.assertEqual(report["return_only_false_successes"], 3)
        self.assertEqual(report["scenario_count"], 8)

if __name__ == "__main__":
    unittest.main()
