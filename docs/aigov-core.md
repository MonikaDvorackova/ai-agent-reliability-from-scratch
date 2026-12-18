# From this toy boundary to AIGov Core

This lesson intentionally uses a process-local, unsigned approval and a fake store.
It is not a wrapper around AIGov Core and does not claim that Core has been tested
by these exercises.

Next, inspect the [AIGov Core repository](https://github.com/AIGovDev/aigov-core)
and its documented quickstart. Compare the toy approval check and observation
with its evidence ledger, offline verification and integration examples.
The user of the real system must still establish the trustworthiness of the
observation channel and correctly integrate every relevant tool boundary.

Exercise: draw a trust-boundary diagram distinguishing the proposal, approval,
tool response, independent state observation and evidence record. Identify
where replay, concurrent writers, and lost responses require additional controls.
