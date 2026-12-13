---
name: crypto-arbitrage
description: >-
  Parallel execution workflow for crypto arbitrage using the Unified Parallel Engine
metadata:
  version: '1.9.0'
  spec_digest: '7323f41e7e225ccc8341b89142ee2b4b16e80168f33c0bd9c3cb7209a177321a'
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
  tags: [finance, crypto, arbitrage, stat-arb]
  concept: CONCEPT:EE-011
---

# Crypto Arbitrage Workflow

**CONCEPT:EE-011**

Scan exchanges for cointegrated pairs, validate pre-trade risk, and submit both arbitrage legs only after the risk check passes.

<!-- spec:begin -->
## Goal

Parallel execution workflow for crypto arbitrage using the Unified Parallel Engine

## Steps

1. Scan exchanges for cointegrated pairs with the meristem `cross_market_arb.py` CointegrationAnalyzer (Step 1).
   - Run: `cross_market_arb.py`
   - Verify: Verify that the output lists at least one pair with a cointegration statistic.
2. Estimate Ornstein-Uhlenbeck mean-reversion parameters for each pair with `graph_analyze` (Step 2).
   - Run: `graph_analyze`
   - Verify: Verify that each pair has a finite reversion speed and half-life.
3. Check whale alerts, funding rates and DEX volumes with the meristem `crypto_connector.py` OnChainAnalytics (Step 3).
   - Run: `crypto_connector.py`
   - Verify: Verify that the output carries a value for each of the three signals.
4. Validate pre-trade risk with `emerald_risk_drawdown_check()` (Step 4).
   - Run: `emerald_risk_drawdown_check()`
   - Verify: Verify that the result is an explicit pass before any order is placed.
5. Submit both legs with `emerald_orders_submit(...)` only after the risk check passed (Step 5).
   - Run: `emerald_orders_submit(...)`
   - Verify: Verify that both legs return an order ID and a status.
6. Persist the run with `graph_write` (Step 6).
   - Run: `graph_write`
   - Verify: Verify that `graph_query` returns the stored arbitrage node.

## Outputs

- Verify that `graph_query` returns the stored arbitrage node.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the output lists at least one pair with a cointegration statistic | Extend the lookback window in Step 1 or add exchanges to the scan |
| Step 2 fails | The check did not hold: Verify that each pair has a finite reversion speed and half-life | Stop, read the output of `graph_analyze`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify that the output carries a value for each of the three signals | Stop, read the output of `crypto_connector.py`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Verify that the result is an explicit pass before any order is placed | Do not submit orders, reduce position size, and rerun `emerald_risk_drawdown_check()` |
| Step 5 fails | The check did not hold: Verify that both legs return an order ID and a status | Do not submit orders, reduce position size, and rerun `emerald_risk_drawdown_check()` |
| Step 6 fails | The check did not hold: Verify that `graph_query` returns the stored arbitrage node | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Pair Scan
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Identify cointegrated pairs across exchanges.
Tool: Route to meristem `cross_market_arb.py` CointegrationAnalyzer.

### Step 2: Ou Estimate [depends_on: pair-scan]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Ornstein-Uhlenbeck parameter estimation for mean-reversion speed.

### Step 3: On Chain Check
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Check whale alerts, funding rates, DEX volumes.
Tool: Route to meristem `crypto_connector.py` OnChainAnalytics.

### Step 4: Risk Check [depends_on: ou-estimate, on-chain-check]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Pre-trade risk validation.
Tool: `emerald_risk_drawdown_check()`

### Step 5: Execute Arb [depends_on: risk-check]
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Submit paired orders via exchange backend.
Tool: `emerald_orders_submit(...)` for both legs.

### Step 6: KG Persistence [depends_on: execute-arb]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Risk check fails | Drawdown or exposure limit is breached | Do not submit orders, reduce position size, and rerun `emerald_risk_drawdown_check()` |
| Only one leg fills | Liquidity or latency differs between exchanges | Close or hedge the filled leg with `emerald_orders_submit(...)` and record the unfilled leg in the report |
| No pairs found | The cointegration window is too short or exchanges have no overlap | Extend the lookback window in Step 1 or add exchanges to the scan |
| Order submission is rejected | Credentials or balance are insufficient | Check the exchange credentials and balances, then resubmit with a corrected size |


## Output
- Crypto Arbitrage results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Pair Scan; Step 3 — On Chain Check
- **After level 0:** Step 2 — Ou Estimate
- **After level 1:** Step 4 — Risk Check
- **After level 2:** Step 5 — Execute Arb
- **After level 3:** Step 6 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
