# US-OVERNIGHT-RESEARCH-LOOP — Overnight news crawling and backtest debate loop

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/overnight-research-loop/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_overnight_research_loop.py`

## User Scenarios & Testing

### User Story 1 - Scan sources, backtest, debate, and compile morning briefing (Priority: P1)

A quant analyst needs to run an overnight research loop: scan academic publications and social feeds for factor hypotheses, run backtests across 50 configurations, debate findings in a swarm, and compile a morning research tearsheet.

**Acceptance Scenarios**.

1. **Given** a list of sources, **When** the quant-analyst loads overnight-research-loop, **Then** it scans sources (data-fetcher, graph_query/sx_search), runs backtests across 50 configs (compute-engine, graph_analyze), debates findings (risk-assessor, graph_query/graph_analyze), compiles the morning tearsheet (report-generator, graph_write/document_tools), and persists with graph_write.

### User Story 2 - Enforce drawdown and cost impact in debate (Priority: P1)

The workflow must include drawdown and cost impact analysis in the debate phase.

**Acceptance Scenarios**.

1. **Given** the approved factor signals, **When** the test reads the Steps, **Then** it finds the explicit requirement for `approved-factor-signals` to include drawdown and cost impact.

## Edge Cases

- No hypotheses found: retry with different source list.
- Backtest fails for a config: skip the config and note.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-OVERNIGHT-RESEARCH-LOOP-R001`, `US-OVERNIGHT-RESEARCH-LOOP-R001.1` to `.5`.
- **FR-002**: The workflow enforces drawdown and cost impact in the debate. Rows: `US-OVERNIGHT-RESEARCH-LOOP-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-OVERNIGHT-RESEARCH-LOOP-R003`.

## Success Criteria

- **SC-001**: The workflow scans, backtests, debates, compiles, and persists. Rows: `US-OVERNIGHT-RESEARCH-LOOP-R001.1` through `.5`.
- **SC-002**: Debate includes drawdown and cost impact. Rows: `US-OVERNIGHT-RESEARCH-LOOP-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the overnight-research-loop workflow that runs overnight crawling and backtest debate.

## Scope and interfaces

In scope: the overnight-research-loop workflow skill and its five steps across four specialist agents.

Out of scope: the individual news sources, the backtesting engine, and the graph database.
