# Optional material: receipts, effects, and observation rows

This is a set of small local exercises, not a required part of the introductory course. No model keys, hosted services or production records are used. None of these five exercises runs or tests AIGov Core.

| Exercise | What to look for |
|---|---|
| JetStream | Both messages have a PubAck and both consumers acknowledge them, but the independent ticket readback only observes the change in one case. |
| Pact | Both loopback providers match the three declared wire responses; a separate SQLite read distinguishes the state. |
| Polars | The exact same event may arrive twice. Count distinct operations; do not turn an unknown observation into no change. Conflicting observations are rejected for reconciliation. |
| Hypothesis | Repeated delivery does not change the summary and missing observations stay unresolved. The model is a toy reducer, not a general claim. |
| Inngest | A fresh test engine seeds a completed step result and then actually reads local SQLite. Three cases include state drift after a prior confirmed match. This does not run the Inngest server or prove production recovery. |

## Run the exercises

From this directory, use Python 3.12:

```bash
python -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python 10-pact-contract-vs-state.py
.venv/bin/python 14-polars-event-counts.py
.venv/bin/python 15-hypothesis-evidence.py
```

For JetStream obtain the Linux or macOS binary from the [official release](https://github.com/nats-io/nats-server/releases/tag/v2.15.4) for your environment. The script starts and stops its own loopback server and uses a fresh temporary store:

```bash
.venv/bin/python 01-jetstream-puback.py --server /path/to/nats-server
```

For Inngest, use Node 24 (including node:sqlite). The SDK test engine is in-process; no events are submitted to a hosted application.

```bash
npm install --ignore-scripts
node 20-inngest-resumed-readback.mjs
```

## Verified environment

Python 3.12.16; SQLite 3.55.0; NATS Server 2.15.4 and nats-py 2.17.0; Pact Python 4.3.0; Polars 1.42.0; Hypothesis 6.177.1; Node 24.24.0, Inngest 4.28.1 and @inngest/test 1.0.0. All the above exercises ran locally on Linux x86_64. The JSON transcripts contain synthetic results only. Results apply to these fixtures and versions, not to production deployments.
