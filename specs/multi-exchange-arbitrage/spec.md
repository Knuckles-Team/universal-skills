# US-MULTI-EXCHANGE-ARBITRAGE — Scan and execute multi-exchange arbitrage

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/multi-exchange-arbitrage/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_multi_exchange_arbitrage.py`

## User Scenarios & Testing

### User Story 1 - Scan and execute fee-adjusted arbitrage (Priority: P1)

A quant analyst needs to scan feeds across spot and derivative exchanges concurrently, compute fee-adjusted spread funding margins, and execute both legs.

**Acceptance Scenarios**.

1. **Given** a set of exchanges, **When** the quant-analyst loads multi-exchange-arbitrage, **Then** it pulls feeds concurrently (data-fetcher, graph_query/sx_search), computes fee-adjusted spreads (compute-engine, graph_analyze), routes both legs (risk-assessor, both legs filled or both cancelled), settles PnL (report-generator, graph_write/document_tools), and persists with graph_write.

### User Story 2 - Enforce both-leg execution (Priority: P1)

The workflow must ensure both legs are executed simultaneously — both filled or both cancelled.

**Acceptance Scenarios**.

1. **Given** an arbitrage opportunity, **When** the workflow reaches Step 3, **Then** it routes both legs and verifies both are filled or both cancelled.

## Edge Cases

- Feed unavailable for an exchange: skip that exchange and note.
- Spread below fee threshold: skip the pair.
- One leg fails to fill: cancel the other leg.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-MULTI-EXCHANGE-ARBITRAGE-R001`, `US-MULTI-EXCHANGE-ARBITRAGE-R001.1` to `.5`.
- **FR-002**: The workflow enforces both-leg execution symmetry. Rows: `US-MULTI-EXCHANGE-ARBITRAGE-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-MULTI-EXCHANGE-ARBITRAGE-R003`.

## Success Criteria

- **SC-001**: The workflow scans feeds, computes spreads, executes both legs, and settles. Rows: `US-MULTI-EXCHANGE-ARBITRAGE-R001.1` through `.5`.
- **SC-002**: Both legs are filled or both cancelled. Rows: `US-MULTI-EXCHANGE-ARBITRAGE-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the multi-exchange-arbitrage workflow that scans and executes fee-adjusted multi-exchange arbitrage.

## Scope and interfaces

In scope: the multi-exchange-arbitrage workflow skill and its five steps across four specialist agents.

Out of scope: the individual exchange feeds, the order execution engine, and the graph database.
