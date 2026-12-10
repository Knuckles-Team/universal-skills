# US-OVERNIGHT-RESEARCH — Unattended overnight research loop (cron)

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/overnight-research/`
Part: skills.library — Skill library
Depends-on: emerald_signals_alpha, data-science-mcp, graph_orchestrate, graph_write, graph_query.
Code: `tests/test_overnight_research.py`

## User Scenarios & Testing

### User Story 1 - Run overnight research loop: generate → backtest → debate → report (Priority: P1)

A researcher needs an unattended overnight research loop running at 10PM ET daily: generate hypotheses from KG signals, backtest them via the data-science-mcp queue, debate the top performers via the trading swarm, persist validated strategies, and generate a ranked research report.

**Acceptance Scenarios**.

1. **Given** the knowledge graph state, **When** the overnight cron runs, **Then** it generates hypotheses (emerald_signals_alpha + KG research query), backtests every hypothesis (data-science-mcp batch queue), debates top performers (graph_orchestrate start_debate), persists validated strategies (graph_write BacktestResult nodes), and writes the ranked research report with recommendations.

### User Story 2 - Enforce max-concurrent cron guard (Priority: P1)

The workflow must enforce max_concurrent: 1 to prevent overlapping runs.

**Acceptance Scenarios**.

1. **Given** a cron run overlap, **When** the workflow detects this, **Then** it inspects the running workflow, cancels or waits for it, and lets the next scheduled run proceed.

## Edge Cases

- Backtest queue never returns: check MCP server health, restart on CPU fallback, rerun Step 2.
- Debate returns no verdict: resubmit with task set to top hypothesis text.
- BacktestResult write rejected: add missing properties, rewrite node.
- Cron run overlaps: cancel or wait for previous run.

## Requirements

- **FR-001**: The workflow invokes five steps in DAG order. Rows: `US-OVERNIGHT-RESEARCH-R001`, `US-OVERNIGHT-RESEARCH-R001.1` to `.5`.
- **FR-002**: The workflow enforces max-concurrent: 1 cron guard. Rows: `US-OVERNIGHT-RESEARCH-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-OVERNIGHT-RESEARCH-R003`.

## Success Criteria

- **SC-001**: The workflow generates, backtests, debates, persists, and reports. Rows: `US-OVERNIGHT-RESEARCH-R001.1` through `.5`.
- **SC-002**: No cron overlaps occur. Rows: `US-OVERNIGHT-RESEARCH-R002`.

## Assumptions

- emerald_signals_alpha, data-science-mcp, graph_orchestrate, graph_write, graph_query are available.
- Cron scheduling is available (10PM ET daily).

## Why a new spec

No spec owns the overnight-research workflow that runs an unattended overnight research loop.

## Scope and interfaces

In scope: the overnight-research workflow skill, its five steps, DAG ordering, and four failure recovery cases.

Out of scope: the individual exchange data, the Qlib backtester, the graph database, and the cron scheduler.
