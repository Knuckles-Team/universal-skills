# US-TELEMETRY-INGESTION — Extract traces from the connected trace service and ingest into KG

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/telemetry-ingestion/`
Depends-on: intake-agent, processor-agent, validator-agent (specialist agents with tools).
Code: `tests/test_telemetry_ingestion.py`

## User Scenarios & Testing

### User Story 1 - Extract anomalous traces from the connected trace service and ingest into KG (Priority: P1)

An operations coordinator needs to extract anomalous execution traces and success rates from the connected trace service, then ingest them into the Knowledge Graph as ExecutionSummary and PerformanceAnomaly nodes.

**Acceptance Scenarios**.

1. **Given** a connected trace service instance, **When** the coordinator loads telemetry-ingestion, **Then** it fetches recent traces (langfuse-mcp trace tools, filters long-running or failed runs, filtered trace list returned), aggregates success rates and token averages (langfuse-mcp metrics tools, success and token values present), ingests ExecutionSummary and PerformanceAnomaly nodes (kg_write Cypher, graph_query returns new nodes with Workflow/Agent/Tool links), and persists with graph_write (graph_query returns persisted records).

## Edge Cases

- No traces found: report and exit.
- Trace fetch fails: retry with different parameters.
- kg_write fails: retry with simpler Cypher query.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-TELEMETRY-INGESTION-R001`, `US-TELEMETRY-INGESTION-R001.1` to `.4`.
- **FR-002**: The workflow ingests ExecutionSummary and PerformanceAnomaly nodes. Rows: `US-TELEMETRY-INGESTION-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-TELEMETRY-INGESTION-R003`.
- **FR-004**: Implicit feedback ingests as typed nodes linked to their traces. Rows: `US-TELEMETRY-INGESTION-R004`.
- **FR-005**: The intake filters private fields and collapses duplicate signals. Rows: `US-TELEMETRY-INGESTION-R005`.
- **FR-006**: The ingestion journey proves the hot path. Rows: `US-TELEMETRY-INGESTION-R006`.

## Success Criteria

- **SC-001**: The workflow fetches traces, aggregates, ingests, and persists. Rows: `US-TELEMETRY-INGESTION-R001.1` through `.4`.
- **SC-002**: ExecutionSummary and PerformanceAnomaly nodes are created. Rows: `US-TELEMETRY-INGESTION-R002`.
- **SC-003**: Implicit feedback signals ingest as filtered typed nodes linked to their traces. Rows: `US-TELEMETRY-INGESTION-R004`, `US-TELEMETRY-INGESTION-R005`.

## Assumptions

- The operations-coordinator agent is available.
- langfuse-mcp is accessible.

## Why a new spec

No spec owns the telemetry-ingestion workflow that extracts traces from the connected trace service and ingests them into the KG.

## Scope and interfaces

In scope: the telemetry-ingestion workflow skill and its four steps across three specialist agents.

Out of scope: the individual traces, the trace service's own server, and the graph database.
