# US-QLIB-FACTOR-BACKTEST — Direct alpha-factor backtest with Qlib

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/qlib-factor-backtest/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, qlib-backtester (atomic skills).
Code: `tests/test_qlib_factor_backtest.py`

## User Scenarios & Testing

### User Story 1 - Backtest alpha-factor definitions with Qlib (Priority: P1)

A researcher needs to ingest market data for a supplied universe and backtest supplied alpha-factor definitions with Qlib. The workflow does not discover new factors or place trades.

**Acceptance Scenarios**.

1. **Given** factor definition(s), asset universe, and date range, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset covering every asset), qlib-backtester (returns backtest_report with performance metrics for each factor), and returns the backtest report.

### User Story 2 - Enforce no factor discovery or trading (Priority: P1)

The workflow does not discover new factors or place trades.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "does not discover new factors or place trades" statement.

## Edge Cases

- Ingest returns empty: check universe for valid symbols.
- Backtest fails: fix factor definition, re-invoke.

## Requirements

- **FR-001**: The workflow invokes two steps. Rows: `US-QLIB-FACTOR-BACKTEST-R001`, `US-QLIB-FACTOR-BACKTEST-R001.1` to `.2`.
- **FR-002**: The workflow enforces no factor discovery or trading. Rows: `US-QLIB-FACTOR-BACKTEST-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-QLIB-FACTOR-BACKTEST-R003`.

## Success Criteria

- **SC-001**: The workflow backtests all supplied factors. Rows: `US-QLIB-FACTOR-BACKTEST-R001.1` through `.2`.
- **SC-002**: No new factors are discovered and no trades are placed. Rows: `US-QLIB-FACTOR-BACKTEST-R002`.

## Assumptions

- quant-data-ingest and qlib-backtester atomic skills are available.
- Timeseries Memory and Qlib backtesting engine are accessible.

## Why a new spec

No spec owns the qlib-factor-backtest workflow that backtests alpha-factor definitions with Qlib.

## Scope and interfaces

In scope: the qlib-factor-backtest workflow skill and its two steps.

Out of scope: the individual factors, the Qlib engine, and the data sources.
