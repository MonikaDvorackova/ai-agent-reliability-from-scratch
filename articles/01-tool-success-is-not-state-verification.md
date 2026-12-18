# Your AI agent reported success. Did it change anything?

A successful tool call, an approved action, and a verified external outcome
are different things. Consider an agent asked to close a support ticket.
A reviewer approves that exact request. The tool returns without an error.
The ticket may still be open.

## A minimal experiment

Run the first lesson from the repository root:

```python
from agent_reliability.core import Action, Approval, MemoryStore, run

action = Action("ticket-1", "status", "closed")
approval = Approval(action.digest(), True)
result = run(action, approval, MemoryStore("no_op"))
print(result.tool_reported_success)  # True
print(result.outcome.value)          # not_verified
```

The deliberately faulty tool returns normally without applying the mutation.
A separate read-back reveals that the desired value is missing. This is a
controlled educational counterexample to return-only verification, not an
estimate of how often real agents fail.

## What should the runtime record?

| Signal | Question it answers |
|---|---|
| Proposal | What does the agent intend to do? |
| Approval | Was that exact action authorized? |
| Tool response | Did the invocation report success or failure? |
| Observation | What state did the observer actually see? |

There are two important asymmetries. An error after a successful write need
not imply failure. An unavailable observation should remain unknown, rather
than being converted into success.

## Try it yourself

The repository includes eight synthetic cases. The return-only baseline
incorrectly declares success in three: a silent no-op, incorrect write, and
observer unavailability. Run `python -m agent_reliability.benchmark` and inspect
the records. Add a ninth failure case and a regression test.

## Beyond this example

Read-back alone does not establish that the agent caused the state, and
our store is a controlled simulation, not an adversarially independent
observer. Real systems need authenticated approvals, attention to concurrent
writers and replay, evidence integrity, and an observation channel with a
well-defined trust boundary.

[AIGov Core](https://github.com/AIGovDev/aigov-core) is a separate project
to explore evidence and governance runtime architecture. This lesson does not
exercise its runtime; see [the follow-up exercise](../docs/aigov-core.md).

[Open the guided notebook](../notebooks/01_approval_is_not_execution.ipynb).
