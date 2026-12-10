# US-STRATEGY-HYPOTHESIS-TO-LIVE — Roll strategy from hypothesis through paper trade to live

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/strategy-hypothesis-to-live/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_strategy_hypothesis_to_live.py`

## User Scenarios & Testing

### User Story 1 - Roll strategy from hypothesis to live capital (Priority: P1)

A quant analyst needs to formulate new trading strategies, run a swarm debate to vet them, backtest them, run paper-trade period, and deploy with restricted capital limits after paper results pass.

**Acceptance Scenarios**.

1. **Given** a research direction, **When** the quant-analyst loads strategy-hypothesis-to-live, **Then** it generates hypotheses (data-fetcher, graph_query/sx_search over regimes/anomalies, returns strategy-blueprint), vets logic through swarm debate (compute-engine, graph_analyze, returns debate-transcript-and-feedback with verdict), backtests over historical window (risk-assessor, returns backtest-performance-metrics with return and drawdown), runs paper-trade period (report-generator, graph_write/document_tools, returns paper-trade-forward-tearsheet covering full period), and deploys with restricted capital limits only after paper results pass (returns live-deployment-receipt showing capital cap applied).

### User Story 2 - Enforce capital cap on live deployment (Priority: P1)

Live deployment must only occur after paper results pass, with restricted capital limits.

**Acceptance Scenarios**.

1. **Given** the live deployment, **When** the test reads the Steps, **Then** it finds the explicit "restricted capital limits only after paper results pass" and "capital cap applied" requirements.

## Edge Cases

- Hypothesis generation returns empty: retry with different data source.
- Debate verdict is reject: stop the workflow.
- Paper trade tearsheet is poor: do not deploy to live.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-STRATEGY-HYPOTHESIS-TO-LIVE-R001`, `US-STRATEGY-HYPOTHESIS-TO-LIVE-R001.1` to `.5`.
- **FR-002**: The workflow enforces capital cap on live deployment. Rows: `US-STRATEGY-HYPOTHESIS-TO-LIVE-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-STRATEGY-HYPOTHESIS-TO-LIVE-R003`.

## Success Criteria

- **SC-001**: The workflow generates, vets, backtests, paper-trades, and deploys. Rows: `US-STRATEGY-HYPOTHESIS-TO-LIVE-R001.1` through `.5`.
- **SC-002**: Live deployment is capped and only after paper results pass. Rows: `US-STRATEGY-HYPOTHESIS-TO-LIVE-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the strategy-hypothesis-to-live workflow that rolls strategies from hypothesis to live capital.

## Scope and interfaces

In scope: the strategy-hypothesis-to-live workflow skill and its five steps across four specialist agents.

Out of scope: the individual exchange data, the debate engine, and the graph database.
