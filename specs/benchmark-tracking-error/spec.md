# US-BENCHMARK-TRACKING-ERROR — Benchmark tracking error and drift alerts workflow

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/benchmark-tracking-error/`
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_benchmark_tracking_error.py`

## User Scenarios & Testing

### User Story 1 - Calculate tracking error and dispatch drift alerts (Priority: P1)

A quant analyst needs to pull daily benchmark indices, calculate tracking error, decompose style attribution, and dispatch drift alerts. The workflow runs as a parallel DAG with four specialist agents.

**Acceptance Scenarios**:

1. **Given** benchmark and holdings returns, **When** the quant-analyst loads benchmark-tracking-error, **Then** it calls data-fetcher (graph_query, sx_search), compute-engine (graph_analyze), risk-assessor (graph_query, graph_analyze), and report-generator (graph_write, document_tools) in DAG order.
2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds benchmark-tracking-error results persisted in KG, structured report, and audit trail.

### User Story 2 - Run as a parallel DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: parallel and specialist_ids with tool assignments.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:

1. **Given** arbora reachable, **When** the workflow runs, **Then** the Execution section states to offload via `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Step 1 (Benchmark Returns Collector) runs first, Step 2 after Step 1, Step 3 after Step 2, Step 4 after Step 3, Step 5 after Step 4.

### User Story 3 - Recover from computation failures (Priority: P2)

The workflow declares four failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:

1. **Given** return series misaligned, **When** the workflow detects this, **Then** it reindexes both series to shared dates before Step 2.
2. **Given** tracking error is NaN, **When** the workflow detects this, **Then** it shortens the window or extends the lookback and re-runs Step 2.
3. **Given** attribution does not sum, **When** the workflow detects this, **Then** it adds missing style factor returns and re-runs Step 3.
4. **Given** alerts not dispatched, **When** the workflow detects this, **Then** it confirms the delivery tool is available and writes verdicts to the report.

## Edge Cases

- Holdings and index have different trading calendars: the recovery reindexes to shared dates.
- Fewer observations than the rolling window: the recovery shortens the window.
- Style factors incomplete: the recovery adds the missing returns and re-runs Step 3.
- Alert channel not configured: the recovery writes verdicts to the report.

## Requirements

- **FR-001**: The workflow invokes five steps with specialist agents in DAG order. Rows: `US-BENCHMARK-TRACKING-ERROR-R001`, `US-BENCHMARK-TRACKING-ERROR-R001.1` to `.5`.
- **FR-002**: The workflow declares parallel execution_mode and four specialist agents with tool assignments. Rows: `US-BENCHMARK-TRACKING-ERROR-R002`.
- **FR-003**: The workflow has four concrete failure recovery cases. Rows: `US-BENCHMARK-TRACKING-ERROR-R003`, `US-BENCHMARK-TRACKING-ERROR-R003.1` to `.4`.

## Success Criteria

- **SC-001**: The workflow calls data-fetcher, compute-engine, risk-assessor, report-generator in DAG order. Rows: `US-BENCHMARK-TRACKING-ERROR-R001.1` through `.5`.
- **SC-002**: The output section includes KG persistence, structured report, and audit trail. Rows: `US-BENCHMARK-TRACKING-ERROR-R001.5`.
- **SC-003**: All four failure recovery cases are present. Rows: `US-BENCHMARK-TRACKING-ERROR-R003.1` through `.4`.

## Assumptions

- The quant-analyst agent is available to run this workflow.
- The four specialist agents are available with their specified tools.
- The arbora graph_orchestrate interface is available for parallel execution.
- Market data is accessible through graph_query and sx_search tools.

## Why a new spec

No spec owns the benchmark-tracking-error workflow that calculates tracking error and dispatches drift alerts.

## Scope and interfaces

In scope: the benchmark-tracking-error workflow skill and its five steps across four specialist agents.

Out of scope: the individual agent implementations, the graph database, the alert delivery system, and live-trade execution systems.
