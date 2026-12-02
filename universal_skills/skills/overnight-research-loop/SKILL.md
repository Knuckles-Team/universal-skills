---
name: overnight-research-loop
skill_type: workflow
description: >-
  Runs overnight crawling of news/publications to generate factor hypotheses, runs backtests in parallel, debates findings, and generates a morning briefing.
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
metadata:
  spec_digest: '07898cd12e05e122dc804a907bc3e36872fd0741626c69e95a430ad9e93c56d5'
  version: '1.7.0'
---

# Overnight Research Loop Workflow

**CONCEPT:EE-011**

Runs overnight crawling of news/publications to generate factor hypotheses, runs backtests in parallel, debates findings, and generates a morning briefing.

## Steps

1. Scan sources with `graph_query` and `sx_search`. Verify that `factor-hypothesis-list` is non-empty.
2. Run backtests with `graph_analyze` across 50 configurations. Verify that `multi-config-backtest-results` has 50 entries.
3. Debate with `graph_query` and `graph_analyze`. Verify that `approved-factor-signals` includes drawdown and cost impact.
4. Compile with `graph_write` and `document_tools`. Verify that `morning-research-tearsheet` opens.
5. Persist with `graph_write`. Verify that a `graph_query` returns the new nodes.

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

<!-- spec:begin -->
## Goal

Overnight news crawling and backtest debate loop

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_analyze`
- `graph_write`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
