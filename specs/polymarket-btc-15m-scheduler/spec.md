# US-POLYMARKET-BTC-15M-SCHEDULER — 7-phase BTC trend prediction on 15m contracts

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/polymarket-btc-15m-scheduler/`
Part: skills.library — Skill library
Depends-on: mcp_market_data, mcp_signals, mcp_strategy, mcp_risk, mcp_orders, infrastructure-orchestrator (atomic skills/tools).
Code: `tests/test_polymarket_btc_15m_scheduler.py`

## User Scenarios & Testing

### User Story 1 - Run 7-phase BTC trend prediction and submit bets (Priority: P1)

An operator needs to run a 7-phase predicative up/down BTC trend prediction strategy on 15-minute contracts: pull 15m candles, compute signals, run the 7-phase algorithm, derive risk parameters, submit CLOB limit orders, and export metrics.

**Acceptance Scenarios**.

1. **Given** a BTC/USD target, **When** the workflow runs, **Then** it pulls 15m candles (mcp_market_data, contiguous window), computes moving averages/variance/z-scores (mcp_signals, no NaN), runs the 7-phase up/down algorithm (mcp_strategy, returns direction + confidence), derives stop-loss/take-profit (mcp_risk, positive and consistent with volatility), submits CLOB limit orders (mcp_orders, returns order id + live/filled status), and exports metrics (infrastructure-orchestrator, exported_metrics_success is true).

### User Story 2 - Enforce data quality checks (Priority: P1)

The workflow must verify data quality at each step.

**Acceptance Scenarios**.

1. **Given** the candle data, **When** the test reads the Steps, **Then** it finds explicit checks: contiguous window, no NaN values, positive risk parameters, and successful metric export.

## Edge Cases

- Candles contain gaps: retry with different window.
- Signals contain NaN: retry with different indicator parameters.
- Order submission fails: retry with different order parameters.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-POLYMARKET-BTC-15M-SCHEDULER-R001`, `US-POLYMARKET-BTC-15M-SCHEDULER-R001.1` to `.6`.
- **FR-002**: The workflow enforces data quality checks at each step. Rows: `US-POLYMARKET-BTC-15M-SCHEDULER-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-POLYMARKET-BTC-15M-SCHEDULER-R003`.

## Success Criteria

- **SC-001**: The workflow completes all six phases: pull, compute, run, derive, submit, export. Rows: `US-POLYMARKET-BTC-15M-SCHEDULER-R001.1` through `.6`.
- **SC-002**: All data quality checks pass. Rows: `US-POLYMARKET-BTC-15M-SCHEDULER-R002`.

## Assumptions

- mcp_market_data, mcp_signals, mcp_strategy, mcp_risk, mcp_orders, and infrastructure-orchestrator are available.
- Polymarket CLOB is accessible.
- Redis/Grafana dashboard is accessible.

## Why a new spec

No spec owns the polymarket-btc-15m-scheduler workflow that runs 7-phase BTC trend prediction on 15m contracts.

## Scope and interfaces

In scope: the polymarket-btc-15m-scheduler workflow skill and its six steps.

Out of scope: the individual Polymarket markets, the BTC price data, and the infrastructure orchestrator.
