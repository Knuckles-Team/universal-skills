# US-STRATEGY-TOURNAMENT — Concurrent backtest 10 strategies and select top models

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/strategy-tournament/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_strategy_tournament.py`

## User Scenarios & Testing

### User Story 1 - Run 10-strategy tournament and select top models (Priority: P1)

A quant analyst needs to perform concurrent backtests across 10 distinct algorithmic strategies, evaluate risk-adjusted metrics, rank return profiles, and select the top models.

**Acceptance Scenarios**.

1. **Given** 10 candidate strategies, **When** the quant-analyst loads strategy-tournament, **Then** it runs concurrent backtests (data-fetcher, graph_query/sx_search, one result per strategy), computes Sharpe/Sortino/Calmar/max drawdown (compute-engine, graph_analyze, all four metrics per strategy), ranks and selects top 3 models (risk-assessor, returns winning-strategies-selection listing exactly top 3), compiles the tournament summary report (report-generator, graph_write/document_tools), and persists with graph_write.

### User Story 2 - Enforce exactly top 3 selection (Priority: P1)

The workflow must select exactly the top 3 strategies.

**Acceptance Scenarios**.

1. **Given** the tournament results, **When** the test reads the Steps, **Then** it finds the explicit "lists exactly the top 3" requirement.

## Edge Cases

- Some strategies fail backtest: note the failure and exclude from ranking.
- Tie for 3rd place: use Calmar ratio as tiebreaker.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-STRATEGY-TOURNAMENT-R001`, `US-STRATEGY-TOURNAMENT-R001.1` to `.5`.
- **FR-002**: The workflow enforces exactly top 3 selection. Rows: `US-STRATEGY-TOURNAMENT-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-STRATEGY-TOURNAMENT-R003`.

## Success Criteria

- **SC-001**: The workflow backtests 10 strategies, computes metrics, ranks, and selects top 3. Rows: `US-STRATEGY-TOURNAMENT-R001.1` through `.5`.
- **SC-002**: Exactly 3 strategies are selected as winners. Rows: `US-STRATEGY-TOURNAMENT-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the strategy-tournament workflow that runs concurrent 10-strategy backtests and selects top models.

## Scope and interfaces

In scope: the strategy-tournament workflow skill and its five steps across four specialist agents.

Out of scope: the individual strategies, the backtesting engine, and the graph database.
