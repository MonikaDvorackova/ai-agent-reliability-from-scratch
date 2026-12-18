# 03. Evaluate under partial observability

**Goal:** Measure disagreements and uncertainty without collapsing everything to success/failure.

```bash
python -m agent_reliability.course evaluation
python -m agent_reliability.benchmark
```

A monitor can call a no-op a success, or call a committed write a failure when the reply is lost. If no read-back is available, mark the result **unknown**, not false or true. The [eight fixed fixtures](../agent_reliability/benchmark.py) cover these cases, plus explicit denial, changed parameters and a state that already met the request.

**Exercise.** From `evaluate()["rows"]`, count unsupported success claims (`tool_success is True` with expected `not_verified` or `unknown`) and verified results missed by the tool-only baseline (`tool_success is False` with expected `verified`). Split unsupported claims into mismatch and missing observation.

**Expected:** All **8/8** expected fixture verdicts match; **7/8** outcomes are known. The return-only baseline makes **3 unsupported success claims** (2 known mismatches, 1 unknown) and misses **1 verified result**. An already satisfied request is not a new successful write.

The cases were selected to exercise behavior, not to estimate rates in a population. Freeze expectations before you run, report each category and its denominator, and challenge the verifier on new scenarios.

[Lesson 02](02-evidence-and-replay.md) · [Lesson 04](04-aigov-core-integration.md)
