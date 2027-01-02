# US-EARNINGS-CALENDAR-PIPELINE — Earnings date discovery and structured ingestion

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/earnings-calendar-pipeline/`
Depends-on: web-search, quant-data-ingest (atomic skills).
Code: `tests/test_earnings_calendar_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Build a structured earnings calendar (Priority: P1)

A quant researcher needs a structured earnings calendar as input to another pipeline. The workflow locates publicly reported earnings-announcement dates for a ticker universe and ingests them into Timeseries Memory.

**Acceptance Scenarios**:.

1. **Given** a ticker universe and lookahead window, **When** the quant-workflow-orchestrator loads earnings-calendar-pipeline, **Then** it calls web-search then quant-data-ingest in sequential order, and returns normalized_earnings_calendar.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds normalized_earnings_calendar stored in Timeseries Memory and the prohibition "Does not forecast surprises or trade around the dates."

### User Story 2 - Enforce scope boundaries (Priority: P1)

This workflow only ingests reported dates. It does not forecast surprises or trade around dates.

The researcher needs reported dates only, so no forecast enters a downstream pipeline.

**Acceptance Scenarios**:.

1. **Given** a request to forecast earnings surprises, **When** the workflow encounters this, **Then** it declines the extra scope, because this workflow only ingests reported dates.
2. **Given** any input configuration, **When** the workflow runs, **Then** the output is only normalized_earnings_calendar.

### User Story 3 - Recover from data pipeline failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** a ticker has no date in the source packet, **When** the workflow detects this, **Then** it widens the lookahead input or searches the company investor-relations page via web-search, and otherwise leaves the ticker out.
2. **Given** quant-data-ingest rejects rows (dates in mixed formats), **When** the workflow detects this, **Then** it normalizes the dates to ISO 8601 and re-invokes quant-data-ingest.
3. **Given** a scope creep request (forecast surprises), **When** the workflow encounters this, **Then** it declines the extra scope.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: sequential and specialist_ids.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Step 0 runs first, Step 1 after Step 0 — in strict sequential order.

## Edge Cases

- A ticker has no public announcement in the lookahead window: the recovery widens the window or searches the investor-relations page.
- Dates in mixed formats: the recovery normalizes to ISO 8601.
- A scope creep request (forecasting): the recovery declines the extra scope.

## Requirements

- **FR-001**: The workflow invokes two specialist skills in order. Rows: `US-EARNINGS-CALENDAR-PIPELINE-R001`, `US-EARNINGS-CALENDAR-PIPELINE-R001.1`, `US-EARNINGS-CALENDAR-PIPELINE-R001.2`.
- **FR-002**: The workflow enforces scope boundaries (no forecasting, no trading). Rows: `US-EARNINGS-CALENDAR-PIPELINE-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-EARNINGS-CALENDAR-PIPELINE-R003`, `US-EARNINGS-CALENDAR-PIPELINE-R003.1` to `.3`.
- **FR-004**: The workflow declares specialist_ids and execution_mode. Rows: `US-EARNINGS-CALENDAR-PIPELINE-R004`.

## Success Criteria

- **SC-001**: The workflow calls web-search then quant-data-ingest in order. Rows: `US-EARNINGS-CALENDAR-PIPELINE-R001.1`, `US-EARNINGS-CALENDAR-PIPELINE-R001.2`.
- **SC-002**: The workflow does not forecast surprises or trade. Rows: `US-EARNINGS-CALENDAR-PIPELINE-R002`.
- **SC-003**: All three failure recovery cases are present with concrete actions. Rows: `US-EARNINGS-CALENDAR-PIPELINE-R003.1` through `.3`.

## Assumptions

- The quant-workflow-orchestrator agent is available to run this workflow.
- Both specialist skills are installed: web-search, quant-data-ingest.
- The arbora graph_orchestrate interface is available for parallel execution.
- Publicly reported earnings dates are accessible through web search.

## Why a new spec

No spec owns the earnings-calendar-pipeline workflow that locates and ingests publicly reported earnings-announcement dates.

## Scope and interfaces

In scope: the earnings-calendar-pipeline workflow skill and its two composed specialist skills.

Out of scope: the individual specialist skills, the quant-data-ingest normalization engine, and any earnings-surprise forecasting or trading systems.
