"""Read two synthetic postconditions without conflating absence and read failure."""
import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path


def select_one(path, statement, params):
    try:
        uri = path.resolve().as_uri() + "?mode=ro"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            return True, db.execute(statement, params).fetchone()
    except sqlite3.Error:
        return False, None


def read_evidence(target, receipts):
    target_ok, row = select_one(
        target, "SELECT state FROM tickets WHERE id = ?", ("ticket-1",)
    )
    if target_ok and row == ("done",):
        effect = "changed"
    elif target_ok and row == ("queued",):
        effect = "unchanged"
    else:
        effect = "unknown"
    receipt_ok, row = select_one(
        receipts, "SELECT id FROM receipts WHERE id = ?", ("op-1",)
    )
    receipt = ("present" if row else "missing") if receipt_ok else "unknown"
    return effect, receipt


def arrange(directory, target_state, receipt_id, receipt_readable=True):
    target, receipts = directory / "target.sqlite", directory / "receipt.sqlite"
    if target_state is not None:
        with closing(sqlite3.connect(target)) as db, db:
            db.execute("CREATE TABLE tickets (id TEXT PRIMARY KEY, state TEXT NOT NULL)")
            db.execute("INSERT INTO tickets VALUES (?, ?)", ("ticket-1", target_state))
    if receipt_readable:
        with closing(sqlite3.connect(receipts)) as db, db:
            db.execute("CREATE TABLE receipts (id TEXT PRIMARY KEY)")
            if receipt_id is not None:
                db.execute("INSERT INTO receipts VALUES (?)", (receipt_id,))
    return target, receipts


CASES = (
    ("done", None, True, ("changed", "missing")),
    ("done", None, False, ("changed", "unknown")),
    ("queued", None, True, ("unchanged", "missing")),
    ("queued", "op-1", True, ("unchanged", "present")),
    (None, "op-1", True, ("unknown", "present")),
    (None, None, True, ("unknown", "missing")),
    (None, None, False, ("unknown", "unknown")),
)


def main():
    for state, receipt_id, readable, expected in CASES:
        with tempfile.TemporaryDirectory() as work:
            observed = read_evidence(*arrange(Path(work), state, receipt_id, readable))
            if observed != expected:
                raise AssertionError((observed, expected))
            print(json.dumps({"effect": observed[0], "receipt": observed[1]}))


if __name__ == "__main__":
    main()
