# 01. Approval is not execution

**Goal:** Tell authorization, a tool's reported completion, and observed state apart.

A reviewer approves closing a synthetic support ticket. The tool returns normally. Is the ticket closed? Approval answers *may this exact action run?* A tool response says what the tool reported. Only a separate read can tell us what the observer saw.

```bash
python -m agent_reliability.course approval
```

The deliberately faulty tool reports success, but the result is `not_verified`: the fake ticket did not change. The read uses the simulated store, not an external observer. A matching value would support a claim about state, not about who caused it.

**Exercise.** In Python, bind an approval to a request to close a ticket. Reuse it for a request with the same ID and key but a different value:

```python
from agent_reliability.core import Action, Approval, MemoryStore, Outcome, run

request = Action("ticket-1", "status", "closed")
approval = Approval(request.digest(), allowed=True)
store = MemoryStore()
result = run(Action("ticket-1", "status", "open"), approval, store)
assert result.outcome is Outcome.BLOCKED
assert result.tool_reported_success is None
assert store.write_calls == 0
```

**Why:** The digest includes the value. The approval is unsigned and local, not a production security control.

[Guided notebook](../notebooks/01_approval_is_not_execution.ipynb) · [Lesson 02](02-evidence-and-replay.md)
