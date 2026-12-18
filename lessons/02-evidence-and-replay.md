# 02. Evidence and replay

**Goal:** Verify and summarize a saved synthetic record without invoking any tool.

```bash
python -m agent_reliability.course evidence
```

The lab writes a JSON Lines file with three verdict records and retains its final digest separately. Replay checks each record against the preceding digest and checks the final digest against the checkpoint. It then counts the recorded outcomes without making a write to the ticket store. The lab changes a verdict in the file to demonstrate a verification failure.

**Exercise.** Use a temporary directory, generate the fixture, then remove its last line:

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from agent_reliability.course import replay, write_evidence

with TemporaryDirectory() as directory:
    path = Path(directory) / "trace.jsonl"
    checkpoint = write_evidence(path, ["verified", "unknown", "blocked"])
    assert replay(path, checkpoint) == {"verified": 1, "unknown": 1, "blocked": 1}
    path.write_bytes(b"".join(path.read_bytes().splitlines(keepends=True)[:-1]))
    try:
        replay(path, checkpoint)
    except ValueError as exc:
        assert str(exc) == "checkpoint mismatch"
    else:
        raise AssertionError("A truncated trace must not pass")
```

**Why:** The remaining records still link correctly, but their final digest differs from the original checkpoint. The checkpoint must be obtained independently and kept trustworthy. This lab replays *recorded verdicts*: it does not reconstruct an action from raw events, authenticate an author, prove any fact in the record, or prevent repeated execution. A fuller replay would record the proposal, approval, tool response and before/after observations separately, distinguishing an unavailable read from an observed missing value.

[Lesson 01](01-approval-is-not-execution.md) · [Lesson 03](03-agent-evaluation.md)
