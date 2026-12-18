# 06. Reconcile a partially completed workflow

**Question:** Which effects are present when a workflow stops between writes?

```bash
python -m agent_reliability.course partial
```

The lab closes a simulated ticket and records a simulated receipt in separate
transactions. One scenario stops after the ticket write. The observer reads
back both postconditions instead of relying on the workflow's last message.

| Scenario | Status | What is missing? |
| --- | --- | --- |
| Both commits observed | `complete` | Nothing |
| Stopped after the first commit | `partial` | The receipt |
| Observer unavailable | `unknown` | Unknown, not an empty list |

## Exercise: pick a recovery step

```python
from agent_reliability.advanced import reconcile

for available in (True, False):
    result = reconcile(stop_after_first=True, observation_available=available)
    print(result["status"], result["missing"])
```

Expect `partial ['receipt_recorded']` and `unknown None`. In the first case,
scope recovery to creating the missing receipt if authorization is still valid.
In the second, restore observation before choosing what to retry. The lab
reports the missing postcondition; it does not execute recovery. It also starts
from a clean fixture, so it does not attribute pre-existing changes to a caller.

Next: [coverage and abstention](07-coverage-and-abstention.md).
