# 04. From the toy harness to AIGov Core

**Goal:** Identify which claims a runtime receipt supports and which need independent observation.

```bash
python -m agent_reliability.course core
```

This command is a local boundary-mapping exercise: it performs no AIGov Core calls and needs no credentials. It demonstrates the same distinction as Lesson 01: a tool reports success, yet separate read-back does not confirm the requested state.

For an optional next step, use the [recorded smolagents demo](https://github.com/AIGovDev/aigov-core/blob/main/docs/demo/smolagents-trusted-execution.mp4) or follow the [upstream local reproduction](https://github.com/AIGovDev/aigov-core/tree/main/examples/integrations/huggingface). The upstream integration uses a real agent SDK and a real local governance runtime, but a scripted model and a synthetic tool effect. It is not a real LLM evaluation or proof of a refund.

**Exercise.** Compare changed arguments, the exactly approved request, and the same request replayed. For each, answer (1) did the registered performer run? (2) what would establish the external effect?

**Expected:** Changed arguments and replay are refused; the exactly approved request invokes the synthetic performer once and produces a receipt. A trusted signature and receipt binding establish which evidence the signer attested to. A read of authoritative external state is still needed to support an effect claim. Compare with [the adapter trust assumptions](https://github.com/AIGovDev/aigov-core/blob/main/docs/integrations/smolagents-trusted-execution.md). Trust the expected verification key from a separate channel, not merely a key embedded in the evidence.

**Capstone:** Add a synthetic delayed-observation case with a frozen expected verdict. Document who supplies the observation, what makes it stale, and when the proper response is `unknown`. Do not add a real account, production service, or customer data.

[Lesson 03](03-agent-evaluation.md) · [AIGov Core connection notes](../docs/aigov-core.md)
