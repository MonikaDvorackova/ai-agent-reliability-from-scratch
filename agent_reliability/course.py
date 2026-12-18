"""Small learning labs: synthetic inputs, no network and no external side effects."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from .advanced import coverage_demo, reconcile, retry_demo
from .benchmark import evaluate
from .core import Action, Approval, MemoryStore, Outcome, run

GENESIS = "0" * 64


def record_digest(previous: str, outcome: str) -> str:
    payload = json.dumps([previous, outcome], separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def write_evidence(path: Path, outcomes: list[str]) -> str:
    """Write a synthetic JSONL fixture and return the checkpoint to retain separately."""
    previous = GENESIS
    with path.open("x", encoding="utf-8", newline="\n") as f:
        for outcome in outcomes:
            Outcome(outcome)
            digest = record_digest(previous, outcome)
            f.write(json.dumps({"previous": previous, "outcome": outcome, "digest": digest}) + "\n")
            previous = digest
    return previous


def replay(path: Path, expected_head: str) -> dict[str, int]:
    """Replay recorded outcomes without calling a tool or rerunning the benchmark."""
    previous = GENESIS
    totals: Counter[str] = Counter()
    with path.open(encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            try:
                entry = json.loads(line)
                if not isinstance(entry, dict) or set(entry) != {"previous", "outcome", "digest"}:
                    raise ValueError("unexpected record schema")
                outcome = Outcome(entry["outcome"]).value
                digest = record_digest(previous, outcome)
                if entry["previous"] != previous or entry["digest"] != digest:
                    raise ValueError("digest or link mismatch")
            except (TypeError, ValueError) as exc:
                raise ValueError(f"line {line_no}: {exc}") from exc
            totals[outcome] += 1
            previous = digest
    if previous != expected_head:
        raise ValueError("checkpoint mismatch")
    return dict(totals)


def evaluate_summary() -> dict:
    rows = evaluate()["rows"]
    known = [r for r in rows if r["observed"] != Outcome.UNKNOWN.value]
    verified = [r for r in rows if r["observed"] == Outcome.VERIFIED.value]
    return {
        "fixtures": len(rows),
        "correct": sum(r["correct"] for r in rows),
        "known_outcomes": len(known),
        "unknown": len(rows) - len(known),
        "verified": len(verified),
        "return_only_false_successes": sum(r["false_success_if_return_only"] for r in rows),
        "outcomes": dict(Counter(r["observed"] for r in rows)),
    }


def demo(lab: str) -> dict:
    if lab == "approval":
        action = Action("ticket-1", "ticket", "closed")
        approval = Approval(action.digest(), allowed=True)
        result = run(action, approval, MemoryStore("no_op"))
        return {"tool_success": result.tool_reported_success, "outcome": result.outcome.value}
    if lab == "evidence":
        with TemporaryDirectory() as directory:
            path = Path(directory) / "evidence.jsonl"
            head = write_evidence(path, ["verified", "unknown", "blocked"])
            totals = replay(path, head)
            path.write_text(path.read_text(encoding="utf-8").replace('"unknown"', '"verified"'),
                            encoding="utf-8")
            try:
                replay(path, head)
            except ValueError:
                return {"replayed": totals, "edited_record_detected": True}
            raise AssertionError("edited record should fail verification")
    if lab == "evaluation":
        return evaluate_summary()
    if lab == "core":
        # This is a local boundary-mapping exercise, not a Core adapter.
        result = demo("approval")
        return {"synthetic": True, "core_called": False,
                "tool_reported_success": result["tool_success"],
                "observed_outcome": result["outcome"],
                "effect_proven_by_signed_receipt_alone": False}
    if lab == "retry":
        return retry_demo()
    if lab == "partial":
        return {"complete": reconcile(), "interrupted": reconcile(stop_after_first=True),
                "unobserved": reconcile(stop_after_first=True, observation_available=False)}
    if lab == "coverage":
        return coverage_demo()
    raise ValueError(f"unknown lab: {lab}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    labs = ("approval", "evidence", "evaluation", "core", "retry", "partial", "coverage")
    parser.add_argument("lab", choices=(*labs, "all"))
    lab = parser.parse_args().lab
    print(json.dumps({name: demo(name) for name in labs} if lab == "all" else demo(lab), indent=2))


if __name__ == "__main__":
    main()
