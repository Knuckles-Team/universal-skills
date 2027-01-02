# US-AUTOMATED-TEARSHEET — Single-strategy backtest and tearsheet workflow

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/automated-tearsheet/`
Depends-on: quant-data-ingest, qlib-backtester, document-converter (atomic skills).
Code: `tests/test_automated_tearsheet.py`

## User Scenarios & Testing

### User Story 1 - Generate a tearsheet from a single backtest (Priority: P1)

A quant researcher wants a formatted performance report from a single strategy backtest. The workflow ingests market data, backtests the strategy with Qlib, and renders the output as a tearsheet document.

**Acceptance Scenarios**:

1. **Given** a strategy definition, asset universe, date range, and benchmark, **When** the quant-workflow-orchestrator loads the automated-tearsheet skill, **Then** it calls quant-data-ingest, qlib-backtester, and document-converter in order, and returns backtest_report and tearsheet_document.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds "Do not place or recommend live trades" and the two output fields.

### User Story 2 - Enforce the no-live-trade boundary (Priority: P1)

This workflow must never place or recommend live trades. It is purely a reporting workflow.

The researcher needs a report-only run, so a backtest never becomes a live trade.

**Acceptance Scenarios**:

1. **Given** any input configuration, **When** the workflow runs, **Then** the output contains only backtest_report and tearsheet_document.
2. **Given** the backtest_report, **When** the test checks for trade recommendations, **Then** it finds the explicit prohibition in the output section.

### User Story 3 - Recover from data and computation failures (Priority: P2)

The workflow declares three failure recovery cases, each with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:

1. **Given** dataset misses instruments, **When** the workflow detects this, **Then** it corrects the ticker list and re-runs Step 0.
2. **Given** backtest errors on the strategy, **When** the workflow detects this, **Then** it adds required fields to the ingest request or fixes the definition and re-runs Step 1.
3. **Given** tearsheet metrics differ from report, **When** the workflow detects this, **Then** it re-runs `$document-converter` with Markdown output and compares against backtest_report.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: sequential and specialist_ids. The Execution section states arbora offload or native sequential execution.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:

1. **Given** arbora reachable, **When** the workflow runs, **Then** the Execution section states to offload via `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Step 0 runs first, Step 1 after Step 0, Step 2 after Step 1 — in strict sequential order.

## Edge Cases

- A quant-data-ingest that returns fewer instruments than requested: the recovery corrects the ticker list and re-runs Step 0.
- A strategy definition that references absent fields: the recovery adds the required fields and re-runs Step 1.
- A document-converter that truncates tables: the recovery re-runs with Markdown output.
- A specialist skill not installed: the workflow fails and reports the missing capability.

## Requirements

- **FR-001**: The workflow invokes three specialist skills in order. Rows: `US-AUTOMATED-TEARSHEET-R001`, `US-AUTOMATED-TEARSHEET-R001.1`, `US-AUTOMATED-TEARSHEET-R001.2`, `US-AUTOMATED-TEARSHEET-R001.3`.
- **FR-002**: The workflow forbids live trades. Rows: `US-AUTOMATED-TEARSHEET-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-AUTOMATED-TEARSHEET-R003`, `US-AUTOMATED-TEARSHEET-R003.1`, `US-AUTOMATED-TEARSHEET-R003.2`, `US-AUTOMATED-TEARSHEET-R003.3`.
- **FR-004**: The workflow declares specialist_ids and execution_mode. Rows: `US-AUTOMATED-TEARSHEET-R004`.

## Success Criteria

- **SC-001**: The workflow calls quant-data-ingest, qlib-backtester, document-converter in order. Rows: `US-AUTOMATED-TEARSHEET-R001.1` through `.3`.
- **SC-002**: The output section forbids live trades. Rows: `US-AUTOMATED-TEARSHEET-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-AUTOMATED-TEARSHEET-R003.1` through `.3`.

## Assumptions

- The quant-workflow-orchestrator agent is available to run this workflow.
- All three specialist skills are installed: quant-data-ingest, qlib-backtester, document-converter.
- Market data is accessible through quant-data-ingest.
- The arbora graph_orchestrate interface is available for parallel execution.

## Why a new spec

No spec owns the automated-tearsheet workflow that generates formatted performance reports from single-strategy backtests.

## Scope and interfaces

In scope: the automated-tearsheet workflow skill and its three composed specialist skills.

Out of scope: the individual specialist skills, the Qlib backtesting engine, the document-converter rendering engine, and live-trade execution systems.
