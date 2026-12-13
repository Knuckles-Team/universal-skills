---
name: strategy-hypothesis-to-live
description: >-
  Formulates new trading strategies, runs a swarm debate to vet them, backtests them, and rolls out from paper trade to live capital endpoints.
metadata:
  version: '1.9.0'
  spec_digest: '3432bd6b0a1fbb36a86a46b8ca26620a5a04ae5c4d40b1ea6b11eab3fe2a5e19'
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
  tags: [lifecycle, backtest, debate, live]
  concept: CONCEPT:EE-011
---

# Strategy Hypothesis To Live Workflow

**CONCEPT:EE-011**

Formulates new trading strategies, runs a swarm debate to vet them, backtests them, and rolls out from paper trade to live capital endpoints.

<!-- spec:begin -->
## Goal

Formulates new trading strategies, runs a swarm debate to vet them, backtests them, and rolls out from paper trade to live capital endpoints.

## Steps

1. Generate hypotheses with `graph_query` and `sx_search` over regimes and anomalies.
   - Run: `graph_query`
   - Verify: `strategy-blueprint` is returned.
2. Vet the logic through the swarm debate with `graph_analyze`.
   - Run: `graph_analyze`
   - Verify: `debate-transcript-and-feedback` records a verdict.
3. Backtest over the historical window with `graph_query` and `graph_analyze`.
   - Run: `graph_query`
   - Verify: `backtest-performance-metrics` includes return and drawdown.
4. Run the paper-trade period using `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: `paper-trade-forward-tearsheet` covers the full period.
5. Deploy with restricted capital limits only after the paper results pass.
   - Run: `live-deployment-receipt`
   - Verify: `live-deployment-receipt` shows the capital cap applied.
6. Persist results with `graph_write` as typed nodes and edges.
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
| Step 1 fails | The check did not hold: `strategy-blueprint` is returned | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `debate-transcript-and-feedback` records a verdict | Revise the blueprint using the feedback and repeat the debate step. |
| Step 3 fails | The check did not hold: `backtest-performance-metrics` includes return and drawdown | Check the data window and parameters, and re-run the backtest before advancing. |
| Step 4 fails | The check did not hold: `paper-trade-forward-tearsheet` covers the full period | Do not advance to live. Analyze the tearsheet and return to the hypothesis step. |
| Step 5 fails | The check did not hold: `live-deployment-receipt` shows the capital cap applied | Stop, read the output of `live-deployment-receipt`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: A `graph_query` lookup of the new nodes returns the persisted records | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Hypothesis Generator
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Formulates new trading strategies using historical market regimes and anomalies data.
Expected: `strategy-blueprint`

### Step 2: Swarm Debate [depends_on: hypothesis-generator]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Runs a quant debate between analyst and trader to vet the strategy logic.
Expected: `debate-transcript-and-feedback`

### Step 3: Backtest Evaluator [depends_on: swarm-debate]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Backtests the strategy over 5 years of historical tick-level data.
Expected: `backtest-performance-metrics`

### Step 4: Paper Trade Run [depends_on: backtest-evaluator]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Deploys to a simulated paper trading exchange for 30 days to measure forward performance.
Expected: `paper-trade-forward-tearsheet`

### Step 5: Live Deploy Gate [depends_on: paper-trade-run]
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Formally deploys the strategy to live execution with restricted capital limits.
Expected: `live-deployment-receipt`

### Step 6: KG Persistence [depends_on: live-deploy-gate]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Debate rejects the strategy | Logic flaws found by the swarm | Revise the blueprint using the feedback and repeat the debate step. |
| Backtest metrics are poor | Overfitting or bad data window | Check the data window and parameters, and re-run the backtest before advancing. |
| Paper trade underperforms backtest | Slippage or regime shift | Do not advance to live. Analyze the tearsheet and return to the hypothesis step. |

## Output
- Strategy Hypothesis To Live results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Hypothesis Generator
- **After level 0:** Step 2 — Swarm Debate
- **After level 1:** Step 3 — Backtest Evaluator
- **After level 2:** Step 4 — Paper Trade Run
- **After level 3:** Step 5 — Live Deploy Gate
- **After level 4:** Step 6 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
