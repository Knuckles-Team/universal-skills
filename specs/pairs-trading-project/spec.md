# US-PAIRS-TRADING-PROJECT — Build pairs trading portfolio project

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/pairs-trading-project/`
Part: skills.library — Skill library
Depends-on: data-science-mcp, Backtrader/Zipline, gh CLI, graph_write.
Code: `tests/test_pairs_trading_project.py`

## User Scenarios & Testing

### User Story 1 - Build pairs trading project end-to-end (Priority: P1)

A quant developer needs to build the pairs-trading portfolio project: find two correlated stocks, test for cointegration, trade the z-score of their spread, backtest leak-free, report full stats, publish a GitHub repo, and persist to the KG.

**Acceptance Scenarios**.

1. **Given** a pair of candidate stocks, **When** the quant-developer loads pairs-trading-project, **Then** it fetches aligned price data (data-science-mcp, yfinance), runs Engle-Granger cointegration test (p-value < 0.05), computes rolling z-score with |z|>2 entry/exit thresholds, backtests in Backtrader/Zipline with fees and slippage, computes Sharpe/max drawdown/CAGR with failing regime identification, publishes the repo (gh repo create), and persists the project (graph_write).

### User Story 2 - Enforce leak-free backtesting (Priority: P1)

The workflow must ensure no forward fill or lookahead data in the backtest.

**Acceptance Scenarios**.

1. **Given** the aligned price series, **When** the test reads the Steps, **Then** it finds the explicit "no forward fill" and "lookahead audit" requirements.

## Edge Cases

- Price data fetch fails: retry with different source.
- Cointegration test fails (p-value >= 0.05): try a different pair.
- Backtest fails: check data alignment and retry.

## Requirements

- **FR-001**: The workflow invokes seven steps. Rows: `US-PAIRS-TRADING-PROJECT-R001`, `US-PAIRS-TRADING-PROJECT-R001.1` to `.7`.
- **FR-002**: The workflow enforces leak-free backtesting. Rows: `US-PAIRS-TRADING-PROJECT-R002`.
- **FR-003**: The workflow requires cointegration p-value < 0.05. Rows: `US-PAIRS-TRADING-PROJECT-R003`.

## Success Criteria

- **SC-001**: The workflow finds, tests, backtests, and publishes a pairs trading strategy. Rows: `US-PAIRS-TRADING-PROJECT-R001.1` through `.7`.
- **SC-002**: No lookahead or forward fill in the backtest. Rows: `US-PAIRS-TRADING-PROJECT-R002`.

## Assumptions

- data-science-mcp, Backtrader/Zipline, gh CLI, and graph_write are available.
- yfinance data access is available.

## Why a new spec

No spec owns the pairs-trading-project workflow that builds a pairs trading portfolio project.

## Scope and interfaces

In scope: the pairs-trading-project workflow skill and its seven steps.

Out of scope: the individual stock data, the backtesting engine, and the graph database.
