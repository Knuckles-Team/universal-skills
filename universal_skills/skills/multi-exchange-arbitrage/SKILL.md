---
name: multi-exchange-arbitrage
description: >-
  Scans feeds across spot and derivative exchanges concurrently, computes fee-adjusted spread funding margins, and executes both legs.
metadata:
  version: '1.9.0'
  spec_digest: '1e986c78ef5cbcaeb686011e9f05940040a69412a7fdba01c9d3d29df99bf330'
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
  tags: [arbitrage, multi-exchange, derivatives, spot]
  concept: CONCEPT:EE-011
---

# Multi Exchange Arbitrage Workflow

**CONCEPT:EE-011**

Scans feeds across spot and derivative exchanges concurrently, computes fee-adjusted spread funding margins, and executes both legs.

<!-- spec:begin -->
## Goal

Scans feeds across spot and derivative exchanges concurrently, computes fee-adjusted spread funding margins, and executes both legs.

## Steps

1. Pull feeds with `graph_query` and `sx_search` concurrently.
   - Run: `graph_query`
   - Verify: `real-time-ticker-feeds` includes every target exchange.
2. Compute fee-adjusted spreads with `graph_analyze`.
   - Run: `graph_analyze`
   - Verify: `arbitrage-spread-metrics` lists net spread after fees per pair.
3. Route both legs with `graph_query` and `graph_analyze` as `risk-assessor`.
   - Run: `graph_query`
   - Verify: `order-execution-status` shows both legs filled or both cancelled.
4. Settle PnL with `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: `settlement-ledger-entries` reconcile to the fills.
5. Persist results with `graph_write`.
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
| Step 1 fails | The check did not hold: `real-time-ticker-feeds` includes every target exchange | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `arbitrage-spread-metrics` lists net spread after fees per pair | Update fee schedule and recompute with `graph_analyze` |
| Step 3 fails | The check did not hold: `order-execution-status` shows both legs filled or both cancelled | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `settlement-ledger-entries` reconcile to the fills | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: A `graph_query` returns the new nodes | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Ticker Scanner
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Pull price feeds across multiple spot and derivative exchange endpoints concurrently.
Expected: `real-time-ticker-feeds`

### Step 2: Spread Analyzer [depends_on: ticker-scanner]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Calculate transaction-fee adjusted funding and spot-futures spreads in real time.
Expected: `arbitrage-spread-metrics`

### Step 3: Order Executor [depends_on: spread-analyzer]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Simultaneously routes buy and sell legs to the respective exchanges.
Expected: `order-execution-status`

### Step 4: Pnl Settler [depends_on: order-executor]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Audits trade fills, records ledger transaction records, and calculates net PnL.
Expected: `settlement-ledger-entries`

### Step 5: KG Persistence [depends_on: pnl-settler]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| One leg fills only | Exchange rejected the second order | Flatten the filled leg and record the failure in the ledger |
| Spread negative after fees | Fee model missing | Update fee schedule and recompute with `graph_analyze` |
| Stale feed | Exchange endpoint lagging | Drop that exchange and rescan |

## Output
- Multi Exchange Arbitrage results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Ticker Scanner
- **After level 0:** Step 2 — Spread Analyzer
- **After level 1:** Step 3 — Order Executor
- **After level 2:** Step 4 — Pnl Settler
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
