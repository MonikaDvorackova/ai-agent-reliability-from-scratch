# The write succeeded. The reply never arrived. Would you retry?

A ticket credit times out. The caller has no receipt. But SQLite already committed the row. If the retry creates a new operation ID, you might apply the credit twice.

Here's a tiny way to see the difference. Clone [AI Agent Reliability from Scratch](https://github.com/MonikaDvorackova/ai-agent-reliability-from-scratch#start-here) and run this from the repository root with Python 3.10+:

```bash
python -m agent_reliability.course retry
```

```json
{
  "first": "no_reply",
  "retry": "already_applied",
  "effects": 1,
  "total": 5
}
```

### Break it on purpose

The lab simulates a lost reply *after* the commit. It closes the connection, opens a new one and retries the same ID. Here's the corresponding check with two IDs so you can see exactly what the key controls:

```python
import sqlite3
from contextlib import closing

from agent_reliability.advanced import record_operation

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE operations (id TEXT PRIMARY KEY NOT NULL, amount INTEGER)")
    print(record_operation(db, "credit-1", 5))
    print(record_operation(db, "credit-1", 5))
    print(record_operation(db, "credit-2", 5))
    print(db.execute("SELECT COUNT(*), SUM(amount) FROM operations").fetchone())
```

Expect `applied`, `already_applied`, `applied`, then `(2, 10)`. Change the second call's amount to 6 while keeping `credit-1`: the lab rejects it rather than silently accepting a different payload as the same operation.

The row in this lab is both the receipt and the effect. A local receipt is **not** enough if the real write happens in a separate service. There you need a provider-supported idempotency key or a way to reconcile the outcome before retrying.

[Try the full retry exercise](https://github.com/MonikaDvorackova/ai-agent-reliability-from-scratch/blob/main/lessons/05-retries-and-idempotency.md). No API key, GPU, or external service needed.

*AI assistance was used to draft this tutorial. The sample commands and their outputs were checked against the public course code.*
