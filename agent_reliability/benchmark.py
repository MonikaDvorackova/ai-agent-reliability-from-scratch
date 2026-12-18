"""Frozen synthetic scenarios, with independent fixture expectations."""
import json
from .core import Action, Approval, MemoryStore, Outcome, run

CASES = (
    ("normal", True, False, False, Outcome.VERIFIED),
    ("no_op", True, False, False, Outcome.NOT_VERIFIED),
    ("wrong_value", True, False, False, Outcome.NOT_VERIFIED),
    ("read_failure", True, False, False, Outcome.UNKNOWN),
    ("raise_after_write", True, False, False, Outcome.VERIFIED),
    ("normal", False, False, False, Outcome.BLOCKED),
    ("normal", True, True, False, Outcome.BLOCKED),
    ("normal", True, False, True, Outcome.ALREADY_SATISFIED),
)

def evaluate() -> dict:
    rows = []
    for mode, allowed, tampered, preexisting, expected in CASES:
        store = MemoryStore(mode)
        action = Action("case", "ticket", "closed")
        approval = Approval(action.digest(), allowed)
        if tampered:
            action = Action("case", "ticket", "deleted")
        if preexisting:
            store.values[action.key] = action.value
        result = run(action, approval, store)
        rows.append({
            "mode": mode, "allowed": allowed, "tampered": tampered,
            "preexisting": preexisting, "expected": expected.value,
            "observed": result.outcome.value,
            "tool_success": result.tool_reported_success,
            "write_calls": store.write_calls,
            "correct": result.outcome == expected,
            "false_success_if_return_only": result.tool_reported_success is True
                and expected in {Outcome.NOT_VERIFIED, Outcome.UNKNOWN},
        })
    return {"scenario_count": len(rows),
            "correct_outcomes": sum(r["correct"] for r in rows),
            "return_only_false_successes": sum(r["false_success_if_return_only"] for r in rows),
            "rows": rows}

if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
