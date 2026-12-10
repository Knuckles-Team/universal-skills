# US-PORTFOLIO-REBALANCE-CYCLE — Audit positions and execute MVO rebalance cycle

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/portfolio-rebalance-cycle/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_portfolio_rebalance_cycle.py`

## User Scenarios & Testing

### User Story 1 - Audit positions and execute MVO rebalance (Priority: P1)

A quant analyst needs to audit current portfolio position ledger weights, calculate MVO targets, size trades, and route rebalances.

**Acceptance Scanners**.

1. **Given** a portfolio, **When** the quant-analyst loads portfolio-rebalance-cycle, **Then** it fetches current holdings and currency weights (data-fetcher, graph_query/sx_search, weights sum to ~100%), runs MVO/Black-Litterman allocation (compute-engine, graph_analyze, target allocations sum to 100% and respect constraints), converts target weights to buy/sell lots (risk-assessor), dispatches orders and checks settlement (report-generator, graph_write, every execution-rebalancing-receipt matches a sized order), and persists with graph_write.

### User Story 2 - Enforce weight sum verification (Priority: P1)

Both current holdings and target allocations must sum to 100%.

**Acceptance Scenarios**.

1. **Given** the portfolio holdings, **When** the test reads the Steps, **Then** it finds explicit weight sum verification for both current and target allocations.

## Edge Cases

- Weights don't sum to ~100%: check for stale data and retry.
- MVO allocation violates constraints: adjust constraints and retry.
- Order dispatch fails: retry individual orders.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-PORTFOLIO-REBALANCE-CYCLE-R001`, `US-PORTFOLIO-REBALANCE-CYCLE-R001.1` to `.5`.
- **FR-002**: The workflow enforces weight sum verification. Rows: `US-PORTFOLIO-REBALANCE-CYCLE-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-PORTFOLIO-REBALANCE-CYCLE-R003`.

## Success Criteria

- **SC-001**: The workflow audits, optimizes, sizes, dispatches, and persists. Rows: `US-PORTFOLIO-REBALANCE-CYCLE-R001.1` through `.5`.
- **SC-002**: Both current and target weights sum to 100%. Rows: `US-PORTFOLIO-REBALANCE-CYCLE-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the portfolio-rebalance-cycle workflow that audits positions and executes MVO rebalance cycles.

## Scope and interfaces

In scope: the portfolio-rebalance-cycle workflow skill and its five steps across four specialist agents.

Out of scope: the individual portfolio holdings, the MVO optimization engine, and the graph database.
