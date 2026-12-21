from unittest import TestCase

from pydantic_approval_readback import run_case


class ApprovalReadbackTests(TestCase):
    def assert_case(self, start, approval, final, calls, effects, observed):
        result = run_case(start, approval)
        self.assertEqual(result["before"], {"state": start, "version": 0, "effect_count": 0})
        self.assertEqual(result["after"], {"state": final, "version": effects, "effect_count": effects})
        self.assertEqual(result["tool_invocations"], calls)
        self.assertEqual(result["effect_count_delta"], effects)
        self.assertEqual(result["observation"], observed)
        self.assertEqual(result["decision"], "approve" if approval else "deny")
        self.assertEqual(result["tool_call_id"], "resolve-demo-1")

    def test_denial_never_calls_tool(self):
        self.assert_case("pending", False, "pending", 0, 0, "DENIED_NOT_ATTEMPTED")

    def test_approval_and_a_change(self):
        self.assert_case("pending", True, "resolved", 1, 1, "OBSERVED_EFFECT")

    def test_approval_and_no_change(self):
        self.assert_case("resolved", True, "resolved", 1, 0, "APPROVED_NO_EFFECT")
