# US-FACTOR-EXPOSURE-MONITOR — Factor exposure snapshot via backtest

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/factor-exposure-monitor/`
Depends-on: quant-data-ingest, qlib-backtester (atomic skills).
Code: `tests/test_factor_exposure_monitor.py`

## User Scenarios & Testing

### User Story 1 - Surface portfolio factor exposure via backtest (Priority: P1)

A researcher wants an evidence-linked factor-exposure snapshot. The workflow ingests current market data and backtests a supplied, already-defined factor set with Qlib to surface the portfolio's present exposure.

**Acceptance Scenarios**:.

1. **Given** a factor set definition, portfolio/holdings, and date range, **When** the quant-workflow-orchestrator loads factor-exposure-monitor, **Then** it calls quant-data-ingest then qlib-backtester in sequential order, and returns factor_exposure_report.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds factor_exposure_report containing a loading for each supplied factor.

### User Story 2 - Enforce no factor discovery (Priority: P1)

This workflow only measures exposure to already-defined factors. It does not discover new factors or place trades.

The researcher needs measurement only, so the report holds no new factor and no trade.

**Acceptance Scenarios**:.

1. **Given** a request to discover factors, **When** the workflow encounters this, **Then** it declines the extra scope.
2. **Given** any input configuration, **When** the workflow runs, **Then** the output is only factor_exposure_report.

### User Story 3 - Recover from data and computation failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** quant-data-ingest misses instruments, **When** the workflow detects this, **Then** it corrects the ticker list and re-runs Step 0.
2. **Given** backtest fails on the factor set, **When** the workflow detects this, **Then** it verifies factor definitions are valid and re-runs Step 1.
3. **Given** a scope creep request (discover factors), **When** the workflow encounters this, **Then** it declines the extra scope.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: sequential and specialist_ids.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Step 0 runs first, Step 1 after Step 0 — in strict sequential order.

## Edge Cases

- quant-data-ingest misses instruments: the recovery corrects the ticker list and re-runs Step 0.
- backtest fails on the factor set: the recovery verifies definitions and re-runs Step 1.
- A scope creep request (discover factors): the recovery declines the extra scope.

## Requirements

- **FR-001**: The workflow invokes two specialist skills in order. Rows: `US-FACTOR-EXPOSURE-MONITOR-R001`, `US-FACTOR-EXPOSURE-MONITOR-R001.1`, `US-FACTOR-EXPOSURE-MONITOR-R001.2`.
- **FR-002**: The workflow enforces no factor discovery (only measures already-defined factors). Rows: `US-FACTOR-EXPOSURE-MONITOR-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-FACTOR-EXPOSURE-MONITOR-R003`, `US-FACTOR-EXPOSURE-MONITOR-R003.1` to `.3`.
- **FR-004**: The workflow declares specialist_ids and execution_mode. Rows: `US-FACTOR-EXPOSURE-MONITOR-R004`.

## Success Criteria

- **SC-001**: The workflow calls quant-data-ingest then qlib-backtester in order. Rows: `US-FACTOR-EXPOSURE-MONITOR-R001.1`, `US-FACTOR-EXPOSURE-MONITOR-R001.2`.
- **SC-002**: The workflow does not discover new factors. Rows: `US-FACTOR-EXPOSURE-MONITOR-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-FACTOR-EXPOSURE-MONITOR-R003.1` through `.3`.

## Assumptions

- The quant-workflow-orchestrator agent is available to run this workflow.
- Both specialist skills are installed: quant-data-ingest, qlib-backtester.
- The arbora graph_orchestrate interface is available for parallel execution.
- Market data is accessible through quant-data-ingest.

## Why a new spec

No spec owns the factor-exposure-monitor workflow that surfaces portfolio exposure to defined factors via backtest.

## Scope and interfaces

In scope: the factor-exposure-monitor workflow skill and its two composed specialist skills.

Out of scope: the individual specialist skills, the Qlib backtesting engine, and factor discovery systems.
