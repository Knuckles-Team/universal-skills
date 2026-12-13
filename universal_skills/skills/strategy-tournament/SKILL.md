---
name: strategy-tournament
description: >-
  Performs concurrent backtests across 10 distinct algorithmic strategies, evaluates risk-adjusted metrics, ranks return profiles, and selects the top models.
metadata:
  version: '1.9.0'
  spec_digest: 'ae7a7e3cf7300e64b68654e105f731deb2e01aee1ccc5e7ecc3a6d1a0e80f63e'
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
  tags: [tournament, evaluation, metrics, selection]
  concept: CONCEPT:EE-011
---

# Strategy Tournament Workflow

**CONCEPT:EE-011**

Performs concurrent backtests across 10 distinct algorithmic strategies, evaluates risk-adjusted metrics, ranks return profiles, and selects the top models.

<!-- spec:begin -->
## Goal

Performs concurrent backtests across 10 distinct algorithmic strategies, evaluates risk-adjusted metrics, ranks return profiles, and selects the top models.

## Steps

1. Run concurrent backtests for the candidate strategies with `graph_query` and `sx_search`.
   - Run: `graph_query`
   - Verify: `batch-backtest-outputs` has one result per strategy.
2. Compute Sharpe, Sortino, Calmar and max drawdown with `graph_analyze`.
   - Run: `graph_analyze`
   - Verify: `strategy-performance-scorecards` has all four metrics per strategy.
3. Rank and select the top models with `graph_query` and `graph_analyze`.
   - Run: `graph_query`
   - Verify: `winning-strategies-selection` lists exactly the top 3.
4. Compile the tearsheet with `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: `tournament-summary-report` is produced.
5. Persist results with `graph_write` as typed nodes and edges.
   - Run: `graph_write`
   - Verify: A `graph_query` lookup of the new nodes returns the persisted records.

## Outputs

- A `graph_query` lookup of the new nodes returns the persisted records.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `batch-backtest-outputs` has one result per strategy | Check its error in the batch output, fix it, and re-run only that strategy. |
| Step 2 fails | The check did not hold: `strategy-performance-scorecards` has all four metrics per strategy | Stop, read the output of `graph_analyze`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `winning-strategies-selection` lists exactly the top 3 | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `tournament-summary-report` is produced | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: A `graph_query` lookup of the new nodes returns the persisted records | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Backtest Batch Runner
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Runs historical backtests concurrently for 10 distinct trading strategies.
Expected: `batch-backtest-outputs`

### Step 2: Metric Evaluator [depends_on: backtest-batch-runner]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Computes Sharpe, Sortino, Calmar ratios, and max drawdown for each candidate.
Expected: `strategy-performance-scorecards`

### Step 3: Ranker Selector [depends_on: metric-evaluator]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Ranks strategies and selects the top 3 best-performing models.
Expected: `winning-strategies-selection`

### Step 4: Synthesis Compiler [depends_on: ranker-selector]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Synthesizes results into a unified strategic tearsheet.
Expected: `tournament-summary-report`

### Step 5: KG Persistence [depends_on: synthesis-compiler]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| A backtest is missing from the batch | Strategy failed to run | Check its error in the batch output, fix it, and re-run only that strategy. |
| Metrics are NaN | Zero-variance or too-short return series | Extend the backtest window and recompute with `graph_analyze`. |
| Ranking is a tie | Equal Sharpe values | Break ties by max drawdown and record the rule in the report. |

## Output
- Strategy Tournament results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Backtest Batch Runner
- **After level 0:** Step 2 — Metric Evaluator
- **After level 1:** Step 3 — Ranker Selector
- **After level 2:** Step 4 — Synthesis Compiler
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
