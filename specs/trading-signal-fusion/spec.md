# US-TRADING-SIGNAL-FUSION — Swarm-debate signal fusion and backtest

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/trading-signal-fusion/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, trading-debate, qlib-backtester (atomic skills).
Code: `tests/test_trading_signal_fusion.py`

## User Scenarios & Testing

### User Story 1 - Fuse candidate signals via debate and backtest (Priority: P1)

A researcher needs to ingest market data, run the TradingAgents swarm debate to vet and fuse a supplied set of candidate trading signals, then backtest the fused signal with Qlib. The workflow does not place trades.

**Acceptance Scenarios**.

1. **Given** candidate signal definitions, asset universe, and date range, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset), trading-debate with dataset and signal definitions (returns fused_signal_verdict), and qlib-backtester with dataset and verdict (returns backtest_report with return and risk metrics), and returns the backtest report.

### User Story 2 - Enforce no trading (Priority: P1)

The workflow does not place trades.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "does not place trades" statement.

## Edge Cases

- Ingest returns empty: check universe for valid symbols.
- Debate returns empty verdict: retry with different signal definitions.
- Backtest fails: fix signal definition, re-invoke.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-TRADING-SIGNAL-FUSION-R001`, `US-TRADING-SIGNAL-FUSION-R001.1` to `.3`.
- **FR-002**: The workflow enforces no trading. Rows: `US-TRADING-SIGNAL-FUSION-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-TRADING-SIGNAL-FUSION-R003`.

## Success Criteria

- **SC-001**: The workflow ingests, fuses signals via debate, and backtests. Rows: `US-TRADING-SIGNAL-FUSION-R001.1` through `.3`.
- **SC-002**: No trades are placed. Rows: `US-TRADING-SIGNAL-FUSION-R002`.

## Assumptions

- quant-data-ingest, trading-debate, and qlib-backtester atomic skills are available.
- Timeseries Memory and Qlib backtesting engine are accessible.

## Why a new spec

No spec owns the trading-signal-fusion workflow that fuses candidate signals via swarm debate and backtests.

## Scope and interfaces

In scope: the trading-signal-fusion workflow skill and its three steps.

Out of scope: the individual signals, the debate engine, the Qlib engine, and the data sources.
