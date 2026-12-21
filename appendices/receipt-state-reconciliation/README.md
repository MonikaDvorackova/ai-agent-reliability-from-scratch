# Worksheet: Known missing is not unknown

Lesson 06 reads two postconditions through one observer. Here the target and the receipt have independent readers: one may return trustworthy data while the other is unavailable. You should not lose known evidence just because a different source failed. You should also not turn failure to read into absence.

The request is a synthetic transition from `queued` to `done` for `ticket-1`, with an operation receipt keyed by `op-1`. Every fixture declares a starting state of `queued`. Two separate local SQLite files are written only to arrange fixture states; an observer opens each file separately in read-only mode.

| Effect reader | Receipt reader | What you may assert |
| --- | --- | --- |
| Changed | Missing | The target transition is observed; no matching receipt was found. |
| Changed | Unknown | The transition is observed; receipt presence is unresolved. |
| Unchanged | Missing | Neither expected postcondition was observed in the available reads. |
| Unchanged | Present | The receipt does not establish that the expected transition occurred. |
| Unknown | Present | A receipt exists; the target transition is unresolved. |
| Unknown | Missing | No matching receipt was found; target state is unresolved. |
| Unknown | Unknown | Neither source supports a conclusion about its postcondition. |

From this directory, run:

```bash
python worksheet.py
python -m unittest -v
```

**Exercise:** Give the receipt file a readable schema but only a row for `op-unrelated`. It must report `missing`, not `present` or `unknown`. Next remove the receipt table entirely: it must report `unknown`, not `missing`. The two cases have different evidence even though neither yields a matching receipt.

**Boundaries:** A successful query with zero matching rows is bounded to that read and key. Neither state nor receipt alone proves which caller caused an effect. Sources are not a shared snapshot; the example does not model concurrent changes, complete log retention, distributed consistency, trusted identity, recovery, or AIGov Core integration. Do not retry an operation automatically based on this worksheet.
