# Extension lab: A Pydantic AI approval is not a recorded effect

**Question:** If a tool call is approved and its run finishes, did the ticket actually change?

The application uses a local scripted `FunctionModel`, not a generative model or an external provider. Pydantic AI still runs its real deferred-approval workflow: the approval-required tool pauses before its body executes, and the second run reuses the message history with a `DeferredToolResults` decision for that exact tool-call ID. A separate SQLite connection is opened read-only before, during the pause, and after the second run. It reads ticket state, version and committed effect count without relying on what either the tool or the agent says.

## Run

Use Python 3.12. Installing the dependency requires a package download once. The example itself does not require network access, model API keys, a GPU, or an AIGov Core service.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python pydantic_approval_readback.py
python -m unittest -v
```

| Decision | Starting → final SQLite state | Tool body invocations | Effect rows added | Classification |
| --- | --- | ---: | ---: | --- |
| Deny | pending → pending | 0 | 0 | DENIED_NOT_ATTEMPTED |
| Approve | pending → resolved | 1 | 1 | OBSERVED_EFFECT |
| Approve | resolved → resolved | 1 | 0 | APPROVED_NO_EFFECT |

Both approved invocations return the same tool string. The deterministic model reports the same completion text in all cases. Neither text is used as the outcome label. The update and its effect row share one transaction. All three fixtures are separate synthetic databases, created and deleted locally.

## Exercise

Predict what the observer should report if it cannot read the target at all. Extend the lab to surface `UNKNOWN` for that condition rather than assuming no change. Test the revised behavior against a missing temporary store. Keep that failure separate from a known denial or an approved no-op.

## Boundaries and related reading

The approval is a fixture input, not a human identity or a demonstration of authorization in a deployed system. The related [Pydantic AI documentation](https://pydantic.dev/docs/ai/tools-toolsets/deferred-tools/) describes at-least-once resumption; this lab does not test crashes, concurrent resumes, authenticated approval, or a multi-service transaction. A read-only second connection is independent of the tool return value, not of its host or the operator. [FunctionModel testing docs](https://pydantic.dev/docs/ai/guides/testing/) explain why this type of test is deterministic. [AIGov Core](https://github.com/AIGovDev/aigov-core) is related work on governance evidence; it is not installed, contacted or integrated by this lab.
