---
name: overnight-research-loop
description: >-
  Runs overnight crawling of news/publications to generate factor hypotheses, runs backtests in parallel, debates findings, and generates a morning briefing.
metadata:
  version: '1.9.0'
  spec_digest: 'e32040c8399139898fb5be44b6bdb218cc06a3336f588951183cca03ead0674f'
  version: '1.9.0'
  skill_type: workflow
  domain: finance-workflows
  agent: quant_analyst
  team_config:
    name: quantitative_trading_team
    task_pattern: quantitative analysis and financial computation
    execution_mode: parallel
    specialist_ids:
      - data-fetcher
      - compute-engine
      - risk-assessor
      - report-generator
    tool_assignments:
      data-fetcher: [graph_query, sx_search]
      compute-engine: [graph_analyze]
      risk-assessor: [graph_query, graph_analyze]
      report-generator: [graph_write, document_tools]
  tags: [overnight, research, backtest, factor]
  concept: CONCEPT:EE-011
---

# Overnight Research Loop Workflow

**CONCEPT:EE-011**

Runs overnight crawling of news/publications to generate factor hypotheses, runs backtests in parallel, debates findings, and generates a morning briefing.

<!-- spec:begin -->
## Goal

Runs overnight crawling of news/publications to generate factor hypotheses, runs backtests in parallel, debates findings, and generates a morning briefing.

## Steps

1. Scan sources with `graph_query` and `sx_search`.
   - Run: `graph_query`
   - Verify: `factor-hypothesis-list` is non-empty.
2. Run backtests with `graph_analyze` across 50 configurations.
   - Run: `graph_analyze`
   - Verify: `multi-config-backtest-results` has 50 entries.
3. Debate with `graph_query` and `graph_analyze`.
   - Run: `graph_query`
   - Verify: `approved-factor-signals` includes drawdown and cost impact.
4. Compile with `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: `morning-research-tearsheet` opens.
5. Persist with `graph_write`.
   - Run: `graph_write`
   - Verify: A `graph_query` returns the new nodes.

## Outputs

- A `graph_query` returns the new nodes.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `factor-hypothesis-list` is non-empty | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `multi-config-backtest-results` has 50 entries | Stop, read the output of `graph_analyze`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `approved-factor-signals` includes drawdown and cost impact | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `morning-research-tearsheet` opens | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: A `graph_query` returns the new nodes | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Hypothesis Crawlers
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Scans academic publications, social feeds, and market tickers overnight to find potential factor ideas.
Expected: `factor-hypothesis-list`

### Step 2: Parallel Backtester [depends_on: hypothesis-crawlers]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Runs backtests concurrently across 50 parameter configurations.
Expected: `multi-config-backtest-results`

### Step 3: Factor Debater [depends_on: parallel-backtester]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Analyzes return profile, drawdown, and transaction cost impact in a swarm debate.
Expected: `approved-factor-signals`

### Step 4: Report Compiler [depends_on: factor-debater]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Compiles findings into a formatted dashboard report for the morning review.
Expected: `morning-research-tearsheet`

### Step 5: KG Persistence [depends_on: report-compiler]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| No hypotheses | Sources unreachable | Test `sx_search` with a simple query and repair the connector before re-scanning |
| Backtests incomplete | Worker timeout | Lower the parallel worker count and re-run only the failed configurations |
| Report empty | Debate produced none | Re-run Step 3 and inspect the debate output via `graph_query` to see why no factor was approved |

## Output
- Overnight Research Loop results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Hypothesis Crawlers
- **After level 0:** Step 2 — Parallel Backtester
- **After level 1:** Step 3 — Factor Debater
- **After level 2:** Step 4 — Report Compiler
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
