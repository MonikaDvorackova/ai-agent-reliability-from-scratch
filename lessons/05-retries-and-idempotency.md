# 05. Retry without repeating the effect

**Question:** The response vanished. Is another write safe?

```bash
python -m agent_reliability.course retry
```

The first call commits a five-unit credit in a temporary SQLite database, then
raises a synthetic lost-response error. A new connection retries the same
operation ID and amount. Expect `no_reply`, `already_applied`, one effect, total 5.

The operation row is both the receipt and the side effect, not a local record
written separately from an external action. A repeated ID may only replay the
original result for the same payload. This example does not guarantee exactly-once
delivery across services, and the fault models a lost reply, not a machine crash.

## Exercise: choose the key

With a disposable SQLite database, run this from the repository root:

```python
import sqlite3
from contextlib import closing
from agent_reliability.advanced import record_operation

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE operations (id TEXT PRIMARY KEY NOT NULL, amount INTEGER)")
    print(record_operation(db, "credit-1", 5))
    print(record_operation(db, "credit-1", 5))
    print(record_operation(db, "credit-2", 5))
    print(db.execute("SELECT COUNT(*) FROM operations").fetchone()[0])
```

Expect `applied`, `already_applied`, `applied`, and 2. Change the second call's
amount to 6: it should raise `ValueError`, not apply a modified credit. Why
would an operation ID generated anew on each retry defeat the protection?

Next: [partial completion](06-partial-completion.md).
