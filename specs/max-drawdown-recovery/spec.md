# US-MAX-DRAWDOWN-RECOVERY — Backtest drawdown episodes and run debate on recovery hypotheses

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/max-drawdown-recovery/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, qlib-backtester, trading-debate (atomic skills).
Code: `tests/test_max_drawdown_recovery.py`

## User Scenarios & Testing

### User Story 1 - Backtest and vet drawdown recovery hypotheses (Priority: P1)

A researcher needs to ingest market data, backtest a supplied strategy to surface its maximum-drawdown episodes, and run the TradingAgents swarm debate to vet a candidate recovery hypothesis for the observed drawdown. The workflow does not place trades or guarantee recovery.

**Acceptance Scenarios**.

1. **Given** a strategy definition, asset universe, date range, and a candidate recovery hypothesis, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset), qlib-backtester (returns backtest_report with drawdown episodes), and trading-debate (returns recovery_hypothesis_verdict), and returns the verdict.

### User Story 2 - Enforce no trading (Priority: P1)

The workflow does not place trades or guarantee recovery.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "does not place trades" and "does not guarantee recovery" statements.

## Edge Cases

- Ingest returns nothing: re-check universe/date range, correct symbols, re-invoke.
- No drawdown episodes surfaced: widen date range or review strategy definition, re-run backtester.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-MAX-DRAWDOWN-RECOVERY-R001`, `US-MAX-DRAWDOWN-RECOVERY-R001.1` to `.3`.
- **FR-002**: The workflow enforces no trading. Rows: `US-MAX-DRAWDOWN-RECOVERY-R002`.
- **FR-003**: The workflow has two failure recovery cases. Rows: `US-MAX-DRAWDOWN-RECOVERY-R003`.

## Success Criteria

- **SC-001**: The workflow surfaces drawdown episodes and returns a recovery verdict. Rows: `US-MAX-DRAWDOWN-RECOVERY-R001.1` through `.3`.
- **SC-002**: No trades are placed. Rows: `US-MAX-DRAWDOWN-RECOVERY-R002`.

## Assumptions

- quant-data-ingest, qlib-backtester, and trading-debate atomic skills are available.
- Timeseries Memory and Qlib backtesting engine are accessible.

## Why a new spec

No spec owns the max-drawdown-recovery workflow that backtests drawdown episodes and debates recovery hypotheses.

## Scope and interfaces

In scope: the max-drawdown-recovery workflow skill and its three steps.

Out of scope: the Qlib engine, the individual strategies, and the trading-debate agent.
