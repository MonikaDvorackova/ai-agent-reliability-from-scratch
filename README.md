# AI Agent Reliability from Scratch

**Educational labs** · Authorization, execution and state verification

**Verification:** Deterministic local exercises and tests · [GitHub Actions](https://github.com/MonikaDvorackova/ai-agent-reliability-from-scratch/actions)

[Research engineering portfolio](https://github.com/MonikaDvorackova)

**A tool can report success without changing the world. Learn to verify what actually happened.**

A free, hands-on mini-course on authorization, execution, evidence and
state verification. The local labs are deterministic and dependency-free.

## Start here

Python 3.10+; no GPU, API keys, model weights, or services required.

```bash
git clone https://github.com/MonikaDvorackova/ai-agent-reliability-from-scratch.git
cd ai-agent-reliability-from-scratch
python -m agent_reliability.course all
python -m unittest discover -s tests -v
```

| Lesson | What you will do |
| --- | --- |
| [01. Approval is not execution](lessons/01-approval-is-not-execution.md) | Compare a tool report with a separate read-back. |
| [02. Evidence and replay](lessons/02-evidence-and-replay.md) | Verify a file of recorded outcomes and detect an edit or truncation. |
| [03. Agent evaluation](lessons/03-agent-evaluation.md) | Score synthetic scenarios and report unknown outcomes separately. |
| [04. AIGov Core integration](lessons/04-aigov-core-integration.md) | Map the local lab to a real SDK demo with simulated effects. |
| [05. Retries and idempotency](lessons/05-retries-and-idempotency.md) | Lose a reply after a SQLite commit and retry without a duplicate effect. |
| [06. Partial completion](lessons/06-partial-completion.md) | Read back a workflow's effects after it stops between writes. |
| [07. Coverage and abstention](lessons/07-coverage-and-abstention.md) | Compare evaluation policies without hiding unknown cases. |

Start with the [guided notebook](notebooks/01_approval_is_not_execution.ipynb)
if you prefer Jupyter. Each chapter also has a terminal-only path and an exercise
with an expected result.

### Choose a learning path

- **Debugging an agent:** start with [05. Retries and idempotency](lessons/05-retries-and-idempotency.md). The SQLite fixture shows why a lost reply doesn't tell you whether the write committed, and how the retry avoids a second effect in that fixture.
- **Evaluating an agent:** start with [03. Agent evaluation](lessons/03-agent-evaluation.md), then [07. Coverage and abstention](lessons/07-coverage-and-abstention.md). The synthetic cases show how unanswered observations affect coverage and why accuracy on decided cases isn't enough.

Both paths run locally without AIGov Core. [04. AIGov Core integration](lessons/04-aigov-core-integration.md) is where the course moves from the fixtures to the SDK and its simulated-effects reference example.

## First experiment

Eight hand-designed synthetic scenarios: correct write, silent no-op, incorrect
write, observer failure, lost response after write, denial, argument tampering,
and pre-existing desired state.

The benchmark reports the expected and observed outcome for each case. The
return-only baseline incorrectly declares success in three fault scenarios.
These are fixture checks, not estimates of real-world incident rates.

## Limits

This is educational code: no LLM, real external service, cryptographic identity,
crash-safe audit log or general concurrency guarantees. Lesson 05 demonstrates
idempotency only for an effect represented by one SQLite row. Read-back is
separate from the write response but uses the same simulated store; it is not
proof of causal attribution or an adversarially independent observer. Never
treat a matching observed state as proof that a particular agent caused it.
No claims of regulatory compliance.

## Companion articles

[Your AI agent reported success. Did it change anything?](articles/01-tool-success-is-not-state-verification.md) — a practical introduction to the reliability boundary.

[The write succeeded. The reply never arrived. Would you retry?](articles/02-the-write-succeeded-the-reply-never-arrived.md) — a runnable SQLite lesson on retries and duplicate effects.

## Continue learning

See [From the toy example to AIGov Core](docs/aigov-core.md) for a trust-boundary
exercise and the next step toward production-oriented governance infrastructure.

Contributions are welcome: add a failure scenario with an expected outcome,
explain why it matters, and include a regression test. Bugs and negative
results are especially valuable.
