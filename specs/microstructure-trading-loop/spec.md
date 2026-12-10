# US-MICROSTRUCTURE-TRADING-LOOP — Full KG-driven microstructure trading loop

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/microstructure-trading-loop/`
Part: skills.library — Skill library
Depends-on: market-analyst, alpha-strategist, risk-manager, execution-specialist, attribution-analyst (specialist agents with tools).
Code: `tests/test_microstructure_trading_loop.py`

## User Scenarios & Testing

### User Story 1 - Orchestrate full KG-driven trading loop (Priority: P1)

A quant analyst needs to orchestrate the full KG-driven microstructure trading loop: curate trading knowledge into the KG, backtest signals and write priors, seed Bayesian signal fusion, run paper-first decisions through the curated trading team, journal each decision, and report graduation eligibility. Paper-first only — never place live orders.

**Acceptance Scenarios**.

1. **Given** a trading book and research, **When** the quant-analyst loads microstructure-trading-loop, **Then** it ingests knowledge and research (market-analyst, emerald_exchange tools), registers the substrate (seed_trading_team, graph_query), backtests signals (alpha-strategist, discards pbo > 0.5), seeds fusion (risk-manager, emerald_signals fuse), runs paper-first decisions (execution-specialist, routes to PAPER backend), journals decisions (attribution-analyst, graph_write), and reports graduation (RiskGuard.evaluate_graduation).

### User Story 2 - Enforce paper-first trading (Priority: P1)

The workflow must only report graduation eligibility — promotion to live remains a human action. All orders route to the PAPER backend.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "paper-first" and "never places live orders" prohibitions.

## Edge Cases

- No knowledge nodes ingested: retry with different input sources.
- Signal backtest pbo > 0.5: discard the signal.
- graph_query returns no team: retry seed_trading_team.

## Requirements

- **FR-001**: The workflow invokes seven steps across five specialist agents. Rows: `US-MICROSTRUCTURE-TRADING-LOOP-R001`, `US-MICROSTRUCTURE-TRADING-LOOP-R001.1` to `.7`.
- **FR-002**: The workflow enforces paper-first trading. Rows: `US-MICROSTRUCTURE-TRADING-LOOP-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-MICROSTRUCTURE-TRADING-LOOP-R003`.

## Success Criteria

- **SC-001**: The workflow orchestrates the full loop: ingest → register → backtest → fuse → decide → journal → report. Rows: `US-MICROSTRUCTURE-TRADING-LOOP-R001.1` through `.7`.
- **SC-002**: All orders route to PAPER backend only. Rows: `US-MICROSTRUCTURE-TRADING-LOOP-R002`.

## Assumptions

- The quant-analyst agent is available.
- emerald_exchange, meristem, medulla, and data-science-mcp tools are accessible.
- arbora graph_write/graph_query/graph_orchestrate is available.

## Why a new spec

No spec owns the microstructure-trading-loop workflow that orchestrates the full KG-driven microstructure trading loop.

## Scope and interfaces

In scope: the trading loop, its seven steps across five specialist agents, and the emerald_exchange integration.

Out of scope: the individual exchanges, the Qlib backtester, and the graph database.
