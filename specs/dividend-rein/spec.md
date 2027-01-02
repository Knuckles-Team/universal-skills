# US-DIVIDEND-REINVESTMENT — Dividend reinvestment with trade execution

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`, `ARBORA-HARNESS-PLUGINS-R001.2`.

## Delivery mapping

Component: `universal_skills/skills/dividend-reinvestment/`
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_dividend_reinvestment.py`

## User Scenarios & Testing

### User Story 1 - Reinvest cash dividends back into the portfolio (Priority: P1)

A quant analyst needs to audit cash dividend payouts, fit target weight deficits, size reinvestment lots, execute buy trades, and persist results to the Knowledge Graph. This workflow DOES place actual trades (dividend reinvestment buys).

**Acceptance Scenarios**:.

1. **Given** dividend receipts, **When** the quant-analyst loads dividend-reinvestment, **Then** it calls data-fetcher (dividend auditor), compute-engine (allocation solver), risk-assessor (lot sizing), report-generator (order runner), and report-generator (KG persistence) in DAG order.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds dividend-reinvestment-logs recording each order with updated lot holdings, plus KG-persisted reinvestment records.

### User Story 2 - Enforce dividend-balance safety (Priority: P1)

The workflow must not spend more on reinvestment than the dividend cash balance available.

The analyst needs this limit, so reinvestment never spends cash the account does not hold.

**Acceptance Scenarios**:.

1. **Given** dividend receipts, **When** the workflow runs Step 3 (lot sizing), **Then** it verifies total cost in sized-dividend-orders does not exceed the dividend cash balance.
2. **Given** dividend receipts are empty, **When** the workflow detects this, **Then** it widens the date range and re-invokes the dividend auditor.

### User Story 3 - Recover from common failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** dividend-ledger-receipts is empty, **When** the workflow detects this, **Then** it widens the dividend date range and re-invokes the auditor.
2. **Given** the target-weight solver fails, **When** the workflow detects this, **Then** it adjusts the target weights or uses a fallback allocation and re-runs Step 2.
3. **Given** order execution fails, **When** the workflow detects this, **Then** it retries the order with a corrected size or switches to a limit order.

### User Story 4 - Run as a parallel DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: parallel and specialist_ids with tool assignments.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Steps run in DAG order with dependencies respected.

## Edge Cases

- Dividend receipts are empty (wrong date range): the recovery widens the date range.
- Target-weight solver fails: the recovery adjusts weights or uses a fallback.
- Order execution fails: the recovery retries with corrected size or limit order.
- A specialist skill not installed: the workflow fails and reports the missing capability.

## Requirements

- **FR-001**: The workflow invokes five steps with specialist agents. Rows: `US-DIVIDEND-REINVESTMENT-R001`, `US-DIVIDEND-REINVESTMENT-R001.1` to `.5`.
- **FR-002**: The workflow enforces dividend-balance safety (total cost ≤ cash balance). Rows: `US-DIVIDEND-REINVESTMENT-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-DIVIDEND-REINVESTMENT-R003`, `US-DIVIDEND-REINVESTMENT-R003.1` to `.3`.
- **FR-004**: The workflow declares parallel execution_mode and four specialist agents with tool assignments. Rows: `US-DIVIDEND-REINVESTMENT-R004`.

## Success Criteria

- **SC-001**: The workflow calls all five steps in the correct DAG order. Rows: `US-DIVIDEND-REINVESTMENT-R001.1` through `.5`.
- **SC-002**: The workflow enforces dividend-balance safety at Step 3. Rows: `US-DIVIDEND-REINVESTMENT-R002`.
- **SC-003**: All three failure recovery cases are present with concrete actions. Rows: `US-DIVIDEND-REINVESTMENT-R003.1` through `.3`.

## Assumptions

- The quant-analyst agent is available to run this workflow.
- The four specialist agents are available with their specified tools.
- The arbora graph_orchestrate interface is available for parallel execution.
- Account ledger events (dividend payouts) are accessible via graph_query and sx_search.

## Why a new spec

No spec owns the dividend-reinvestment workflow that audits payouts, fits weight deficits, and executes reinvestment trades.

## Scope and interfaces

In scope: the dividend-reinvestment workflow skill and its five steps across four specialist agents, including the dividend-balance safety gate.

Out of scope: the individual agent implementations, the graph database, and the emerald order execution engine.
