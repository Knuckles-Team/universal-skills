# US-MULTI-STRATEGY-ALLOCATION — Backtest multiple strategies and debate allocation evidence

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/multi-strategy-allocation/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, qlib-backtester, trading-debate (atomic skills).
Code: `tests/test_multi_strategy_allocation.py`

## User Scenarios & Testing

### User Story 1 - Backtest strategies and vet allocation evidence (Priority: P1)

A researcher needs to ingest market data, backtest a supplied set of candidate strategies with Qlib, and run the TradingAgents swarm debate to vet the backtested evidence as input to an allocation decision. The workflow does not execute the allocation or place trades.

**Acceptance Scenarios**.

1. **Given** candidate strategy definitions, asset universe, and date range, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset), qlib-backtester for each strategy (returns strategy_backtest_reports), and trading-debate (returns allocation_evidence_verdict), and returns the verdict.

### User Story 2 - Enforce no execution (Priority: P1)

The workflow does not execute the allocation or place trades.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "does not execute the allocation or place trades" statement.

## Edge Cases

- Ingest returns nothing: re-check universe/date range, correct symbols, re-invoke.
- Only some strategies produce reports: identify missing strategy, fix definition, re-invoke.
- Verdict ignores a strategy: pass the complete strategy_backtest_reports set to trading-debate.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-MULTI-STRATEGY-ALLOCATION-R001`, `US-MULTI-STRATEGY-ALLOCATION-R001.1` to `.3`.
- **FR-002**: The workflow enforces no execution. Rows: `US-MULTI-STRATEGY-ALLOCATION-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-MULTI-STRATEGY-ALLOCATION-R003`.

## Success Criteria

- **SC-001**: The workflow backtests all strategies and returns an allocation verdict. Rows: `US-MULTI-STRATEGY-ALLOCATION-R001.1` through `.3`.
- **SC-002**: No trades are placed. Rows: `US-MULTI-STRATEGY-ALLOCATION-R002`.

## Assumptions

- quant-data-ingest, qlib-backtester, and trading-debate atomic skills are available.
- Timeseries Memory and Qlib backtesting engine are accessible.

## Why a new spec

No spec owns the multi-strategy-allocation workflow that backtests multiple strategies and debates allocation evidence.

## Scope and interfaces

In scope: the multi-strategy-allocation workflow skill and its three steps.

Out of scope: the Qlib engine, the individual strategies, and the trading-debate agent.
