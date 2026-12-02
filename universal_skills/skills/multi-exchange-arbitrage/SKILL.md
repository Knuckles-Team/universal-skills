---
name: multi-exchange-arbitrage
skill_type: workflow
description: >-
  Scans feeds across spot and derivative exchanges concurrently, computes fee-adjusted spread funding margins, and executes both legs.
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
metadata:
  spec_digest: '2ca938becf4ffd9ebc04ef7fbf3819252ce6c942979270fbf5a0a9c39c68b546'
  version: '1.7.0'
---

# Multi Exchange Arbitrage Workflow

**CONCEPT:EE-011**

Scans feeds across spot and derivative exchanges concurrently, computes fee-adjusted spread funding margins, and executes both legs.

## Steps

1. Pull feeds with `graph_query` and `sx_search` concurrently. Verify that `real-time-ticker-feeds` includes every target exchange.
2. Compute fee-adjusted spreads with `graph_analyze`. Verify that `arbitrage-spread-metrics` lists net spread after fees per pair.
3. Route both legs with `graph_query` and `graph_analyze` as `risk-assessor`. Verify that `order-execution-status` shows both legs filled or both cancelled.
4. Settle PnL with `graph_write` and `document_tools`. Verify that `settlement-ledger-entries` reconcile to the fills.
5. Persist results with `graph_write`. Verify that a `graph_query` returns the new nodes.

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

<!-- spec:begin -->
## Goal

Scan and execute multi-exchange arbitrage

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
