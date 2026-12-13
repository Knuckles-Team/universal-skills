# US-TELEMETRY-INGESTION — Quickstart

Load the workflow in any agent harness that installs `SKILL.md` folders,
then run it against a connected trace service:

1. Fetch recent traces and filter long-running or failed runs.
2. Aggregate success rates and token averages.
3. Ingest `ExecutionSummary` and `PerformanceAnomaly` nodes.
4. Persist results as typed nodes and edges.

Scenario: an operations coordinator turns one window of production traces
into eval facts in one run — the filtered traces, the aggregates, the
summary and anomaly nodes, and the implicit feedback signals ingested as
`EvalFeedback` nodes linked to their traces.

Proof scenario and test command:

```sh
uv run --frozen --no-sync pytest tests/test_telemetry_ingestion.py -q
```

The hot-path journey (`US-TELEMETRY-INGESTION-R006`, planned) drives the
workflow text over the committed workflow folder; the KG-side persistence
is proven by the owning repositories' tests.
