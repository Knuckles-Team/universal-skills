# US-POLYMARKET-PAIRED-ARBITRAGE — Scan Polymarket for correlated price anomalies

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/polymarket-paired-arbitrage/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_polymarket_paired_arbitrage.py`

## User Scenarios & Testing

### User Story 1 - Scan and execute paired arbitrage on Polymarket (Priority: P1)

A quant analyst needs to scan contract books across Polymarket and other event platforms for correlated price anomalies, simulate execution impact, audit margin/collateral/drawdown limits, and execute vetted arbitrage orders.

**Acceptance Scenarios**.

1. **Given** Polymarket and other event platforms, **When** the quant-analyst loads polymarket-paired-arbitrage, **Then** it scans for correlated price anomalies (data-fetcher, graph_query/sx_search), simulates liquidity/spreads/execution impact (compute-engine, graph_analyze), audits margin/collateral/drawdown limits (risk-assessor), executes vetted orders (report-generator, graph_write), and persists with graph_write.

### User Story 2 - Enforce margin and drawdown audits (Priority: P1)

The workflow must audit margin, collateral, and drawdown limits before any order is sent.

**Acceptance Scenarios**.

1. **Given** an arbitrage opportunity, **When** the workflow reaches Step 3, **Then** it produces margin-safety-bounds for each opportunity before any order is sent.

## Edge Cases

- No anomalies found: report and exit.
- Margin audit fails: skip the opportunity.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-POLYMARKET-PAIRED-ARBITRAGE-R001`, `US-POLYMARKET-PAIRED-ARBITRAGE-R001.1` to `.5`.
- **FR-002**: The workflow enforces margin, collateral, and drawdown audits. Rows: `US-POLYMARKET-PAIRED-ARBITRAGE-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-POLYMARKET-PAIRED-ARBITRAGE-R003`.

## Success Criteria

- **SC-001**: The workflow scans, simulates, audits, executes, and persists. Rows: `US-POLYMARKET-PAIRED-ARBITRAGE-R001.1` through `.5`.
- **SC-002**: All opportunities pass margin and drawdown audits before execution. Rows: `US-POLYMARKET-PAIRED-ARBITRAGE-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the polymarket-paired-arbitrage workflow that scans for correlated price anomalies.

## Scope and interfaces

In scope: the polymarket-paired-arbitrage workflow skill and its five steps across four specialist agents.

Out of scope: the individual Polymarket markets, the simulation engine, and the graph database.
