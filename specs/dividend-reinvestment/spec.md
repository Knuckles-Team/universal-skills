# US-DIVIDEND-REINVESTMENT — Audit dividends and execute reinvestment trades

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/dividend-reinvestment/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_dividend_reinvestment.py`

## User Scenarios & Testing

### User Story 1 - Audit dividends and execute reinvestment trades (Priority: P1)

A quant analyst needs to audit cash dividend payouts, fit target weight deficits, size reinvestment lots, and execute trades.

**Acceptance Scenarios**.

1. **Given** a portfolio, **When** the quant-analyst loads dividend-reinvestment, **Then** it audits dividend receipts (data-fetcher, graph_query/sx_search, lists at least one cash dividend payout with amount and date), solves target weights (compute-engine, graph_analyze, names each under-allocated holding with weight deficit), sizes buy lots (risk-assessor, graph_query/graph_analyze, total cost in sized-dividend-orders does not exceed dividend cash balance), executes the trades (report-generator, graph_write/document_tools, dividend-reinvestment-logs records each order with updated lot holdings), and persists to KG (graph_write, graph_query returns linked reinvestment records).

### User Story 2 - Enforce cash balance cap (Priority: P1)

The total cost of reinvestment lots must not exceed the dividend cash balance.

**Acceptance Scenarios**.

1. **Given** the sized orders, **When** the test reads the Steps, **Then** it finds the explicit "total cost does not exceed the dividend cash balance" requirement.

## Edge Cases

- No dividend payouts: report and exit.
- Weight deficit computation fails: retry with different parameters.
- Order execution fails: retry with different parameters.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-DIVIDEND-REINVESTMENT-R001`, `US-DIVIDEND-REINVESTMENT-R001.1` to `.5`.
- **FR-002**: The workflow enforces cash balance cap on reinvestment. Rows: `US-DIVIDEND-REINVESTMENT-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-DIVIDEND-REINVESTMENT-R003`.

## Success Criteria

- **SC-001**: The workflow audits, solves, sizes, executes, and persists. Rows: `US-DIVIDEND-REINVESTMENT-R001.1` through `.5`.
- **SC-002**: Total reinvestment cost does not exceed dividend cash. Rows: `US-DIVIDEND-REINVESTMENT-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the dividend-reinvestment workflow that audits dividends and executes reinvestment trades.

## Scope and interfaces

In scope: the dividend-reinvestment workflow skill and its five steps across four specialist agents.

Out of scope: the individual dividend payouts, the weight fitting engine, and the graph database.
