"""Advanced offline exercises. Effects are rows in a local or in-memory database."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory


class LostReply(RuntimeError):
    """The exercise lost a reply after the SQLite transaction committed."""


def record_operation(db: sqlite3.Connection, operation: str, amount: int,
                     *, lose_reply: bool = False) -> str:
    """Bind the operation ID to its payload; the row is both receipt and effect."""
    with db:
        inserted = db.execute(
            "INSERT INTO operations VALUES (?, ?) ON CONFLICT(id) DO NOTHING",
            (operation, amount),
        ).rowcount
        if not inserted:
            (original,) = db.execute(
                "SELECT amount FROM operations WHERE id = ?", (operation,)
            ).fetchone()
            if original != amount:
                raise ValueError("operation ID reused with a different payload")
    if lose_reply:
        raise LostReply("reply lost after commit")
    return "applied" if inserted else "already_applied"


def retry_demo() -> dict:
    with TemporaryDirectory() as folder:
        path = Path(folder) / "operations.sqlite"
        with closing(sqlite3.connect(path)) as db:
            db.execute("CREATE TABLE operations (id TEXT PRIMARY KEY NOT NULL, amount INTEGER)")
            try:
                record_operation(db, "op-1", 5, lose_reply=True)
            except LostReply:
                first = "no_reply"
            else:
                raise AssertionError("fault did not trigger")
        # A fresh connection stands in for a restarted caller.
        with closing(sqlite3.connect(path)) as db:
            retry = record_operation(db, "op-1", 5)
            effects, total = db.execute("SELECT COUNT(*), SUM(amount) FROM operations").fetchone()
    return {"first": first, "retry": retry, "effects": effects, "total": total}


def reconcile(*, stop_after_first: bool = False, observation_available: bool = True) -> dict:
    """Run two local effects with separate commits, then read back what persisted."""
    expected = {"ticket_closed", "receipt_recorded"}
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute("CREATE TABLE effects (name TEXT PRIMARY KEY)")
        with db:
            db.execute("INSERT INTO effects VALUES ('ticket_closed')")
        if not stop_after_first:
            with db:
                db.execute("INSERT INTO effects VALUES ('receipt_recorded')")
        if not observation_available:
            return {"status": "unknown", "observed": None, "missing": None}
        observed = {name for (name,) in db.execute("SELECT name FROM effects")}
    missing = expected - observed
    return {"status": "partial" if missing else "complete",
            "observed": sorted(observed), "missing": sorted(missing)}


def score_decisions(fixtures: list[tuple[bool, bool | None]]) -> dict:
    """Each pair is (known fixture truth, decision); None represents abstention."""
    if not fixtures:
        raise ValueError("at least one fixture is required")
    decided = [(truth, decision) for truth, decision in fixtures if decision is not None]
    accepted = [(truth, decision) for truth, decision in decided if decision]
    false_successes = sum(not truth for truth, _ in accepted)
    return {
        "fixtures": len(fixtures),
        "decided": len(decided),
        "abstentions": len(fixtures) - len(decided),
        "coverage": len(decided) / len(fixtures),
        "accuracy_when_decided": (sum(t == d for t, d in decided) / len(decided)
                                  if decided else None),
        "success_claims": len(accepted),
        "false_successes": false_successes,
        "false_share_of_success_claims": (false_successes / len(accepted) if accepted else None),
    }


def coverage_demo() -> dict:
    conservative = [(True, True), (False, False), (True, None), (False, None)]
    optimistic = [(truth, True if decision is None else decision)
                  for truth, decision in conservative]
    return {"conservative": score_decisions(conservative),
            "optimistic": score_decisions(optimistic)}
