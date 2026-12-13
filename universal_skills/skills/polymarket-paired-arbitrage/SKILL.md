---
name: polymarket-paired-arbitrage
description: >-
  Scans contract books across Polymarket and other event platforms to identify correlated price anomalies, simulates execution impact, and routes arbitrage trades.
metadata:
  version: '1.9.0'
  spec_digest: '89737de0a8a6ec8929fe211abbe6167e453b4932e2f772483f3c029c3a243130'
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
  tags: [arbitrage, polymarket, execution, simulation]
  concept: CONCEPT:EE-011
---

# Polymarket Paired Arbitrage Workflow

**CONCEPT:EE-011**

Scans contract books across Polymarket and other event platforms to identify correlated price anomalies, simulates execution impact, and routes arbitrage trades.

<!-- spec:begin -->
## Goal

Scans contract books across Polymarket and other event platforms to identify correlated price anomalies, simulates execution impact, and routes arbitrage trades.

## Steps

1. Scan Polymarket and other event platforms for correlated price anomalies with `graph_query` and `sx_search`.
   - Run: `graph_query`
   - Verify: The output names at least one `arbitrage-opportunities` entry or states that none exist.
2. Simulate liquidity, spreads and execution impact with `graph_analyze`.
   - Run: `graph_analyze`
   - Verify: `simulated-execution-impacts` covers every scanned opportunity.
3. Audit margin, collateral and drawdown limits with `graph_query` and `graph_analyze`.
   - Run: `graph_query`
   - Verify: `margin-safety-bounds` is produced for each opportunity before any order is sent.
4. Execute the vetted orders and record receipts using `graph_write`.
   - Run: `graph_write`
   - Verify: Every `arbitrage-execution-receipts` entry maps to an opportunity that passed both the simulation and the margin audit.
5. Persist the results as typed nodes and edges with `graph_write`.
   - Run: `graph_write`
   - Verify: A follow-up `graph_query` returns the new nodes linked to existing domain entities.

## Outputs

- A follow-up `graph_query` returns the new nodes linked to existing domain entities.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The output names at least one `arbitrage-opportunities` entry or states that none exist | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `simulated-execution-impacts` covers every scanned opportunity | Stop, read the output of `graph_analyze`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `margin-safety-bounds` is produced for each opportunity before any order is sent | Reduce the order size to the bound reported by the risk step and re-submit only that order. |
| Step 4 fails | The check did not hold: Every `arbitrage-execution-receipts` entry maps to an opportunity that passed both the simulation and the margin audit | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
| Step 5 fails | The check did not hold: A follow-up `graph_query` returns the new nodes linked to existing domain entities | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

### Step 1: Paired Market Scanner
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Scans contract books across Polymarket and other event platforms to identify correlated price anomalies.
Expected: `arbitrage-opportunities`

### Step 2: Order Book Simulator [depends_on: paired-market-scanner]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Simulates liquidity, bid-ask spreads, and execution impact to verify arbitrage feasibility.
Expected: `simulated-execution-impacts`

### Step 3: Risk Margin Calculator [depends_on: paired-market-scanner]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Audits margin utilization limits, collateral safety, and maximum drawdown risk.
Expected: `margin-safety-bounds`

### Step 4: Trade Execution Engine [depends_on: order-book-simulator, risk-margin-calculator]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Executes execution orders across exchange endpoints and records trades.
Expected: `arbitrage-execution-receipts`

### Step 5: KG Persistence [depends_on: trade-execution-engine]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| No opportunities found | Scanner sources returned empty books | Re-run the scan with `sx_search` against a wider set of platforms and compare the quoted contracts. |
| Order is blocked at execution | `margin-safety-bounds` was breached | Reduce the order size to the bound reported by the risk step and re-submit only that order. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
| `graph_orchestrate` cannot run the DAG | arbora is unreachable | Skip the offload and execute the steps natively in dependency order as described under `## Execution`. |

## Output
- Polymarket Paired Arbitrage results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Paired Market Scanner
- **After level 0:** Step 2 — Order Book Simulator; Step 3 — Risk Margin Calculator
- **After level 1:** Step 4 — Trade Execution Engine
- **After level 2:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
