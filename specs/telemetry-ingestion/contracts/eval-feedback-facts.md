# Contract — eval-feedback-facts

Provider: universal-skills US-TELEMETRY-INGESTION-R004
Consumer: medulla MEDULLA-DECISION-ENGINE-R904.3

## Wire shape

The workflow ingests implicit feedback from production traces: each user
acceptance, correction or follow-up-retry signal becomes an `EvalFeedback`
node linked to the trace it belongs to (`US-TELEMETRY-INGESTION-R004`).
The node carries the signal kind, the trace link and the intake digest;
private fields never cross the filter (`US-TELEMETRY-INGESTION-R005`).
The engine disagreement and feedback mining family
(`MEDULLA-DECISION-ENGINE-R904.3`) reads those nodes as eval facts for
disagreement mining and inter-rater agreement. This repository ships the
workflow text only; the KG holds the nodes and the engine mines them.

## Refusal codes

The producer refuses `FEEDBACK_SIGNAL_UNREADABLE` (an unreadable signal)
and `FEEDBACK_SIGNAL_UNFILTERABLE` (a signal that cannot be stripped); it
never writes a partial record. The consumer refuses with its own codes on
the engine side; this repository does not re-map them.

## Authoritative types

The node kinds (`ExecutionSummary`, `PerformanceAnomaly`, `EvalFeedback`)
are this workflow's committed vocabulary; the KG ontology that types them
is the engine's. The filter contract (private-field stripping, duplicate
collapse per trace) is this repository's; the mining reads are the
engine's.

## Test vectors

- `US-TELEMETRY-INGESTION-R004` <-> `MEDULLA-DECISION-ENGINE-R904.3`: the
  ingested `EvalFeedback` nodes are the facts the engine mines; the shape
  is proven by `tests/test_telemetry_ingestion.py::test_feedback_signals_ingest_as_typed_nodes_linked_to_traces`
  (planned) and the mining read by the engine family's own bound test
  (planned there).
