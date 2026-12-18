# AI Agent Reliability from Scratch

**A tool can report success without changing the world. Learn to verify what actually happened.**

A hands-on, dependency-free first lesson on AI agent authorization and state
verification. Start with a deliberately small deterministic example, then
inject failures and compare tool self-reports against a separate read-back.

## Run in two commands

Python 3.10+; no GPU, model weights, API keys or services required.

```bash
git clone https://github.com/MonikaDvorackova/ai-agent-reliability-from-scratch.git
cd ai-agent-reliability-from-scratch
python -m agent_reliability.benchmark
python -m unittest discover -s tests -v
```

Open [Lesson 01](notebooks/01_approval_is_not_execution.ipynb) in Jupyter for the guided version (optional Jupyter installation).

## What you will build

| Lesson | Topic | Status |
| --- | --- | --- |
| 01 | Approval binding, tool execution, independent observation | Available |
| 02 | Durable evidence and replay | Planned |
| 03 | Agent evaluation under partial observability | Planned |
| 04 | Integration with a real agent and AIGov Core | Planned |

## First experiment

Eight hand-designed synthetic scenarios: correct write, silent no-op, incorrect
write, observer failure, lost response after write, denial, argument tampering,
and pre-existing desired state.

The benchmark reports the expected and observed outcome for each case. The
return-only baseline incorrectly declares success in three fault scenarios.
These are fixture checks, not estimates of real-world incident rates.

## Limits

This is educational code: no LLM, real external service, cryptographic identity,
durable audit log, concurrency guarantees or replay protection. Read-back is
separate from the write response but uses the same simulated store; it is not
proof of causal attribution or an adversarially independent observer. Never
treat a matching observed state as proof that a particular agent caused it.
No claims of regulatory compliance.

## Companion article

[Your AI agent reported success. Did it change anything?](articles/01-tool-success-is-not-state-verification.md) — a practical introduction to the reliability boundary.

## Continue learning

See [From the toy example to AIGov Core](docs/aigov-core.md) for a trust-boundary
exercise and the next step toward production-oriented governance infrastructure.

Contributions are welcome: add a failure scenario with an expected outcome,
explain why it matters, and include a regression test. Bugs and negative
results are especially valuable.
