---
name: options-volatility-surface
description: >-
  Fetches multi-expiry options chain price metrics, fits implied volatility surface curves, and identifies skew arbitrage.
metadata:
  version: '1.9.0'
  spec_digest: '895acf36195c59d24a893174d55908c2235d4b7504fc067cd04dd2b668ec43eb'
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
  tags: [options, volatility, iv, skew]
  concept: CONCEPT:EE-011
---

# Options Volatility Surface Workflow

**CONCEPT:EE-011**

Fetches multi-expiry options chain price metrics, fits implied volatility surface curves, and identifies skew arbitrage.

<!-- spec:begin -->
## Goal

Fetches multi-expiry options chain price metrics, fits implied volatility surface curves, and identifies skew arbitrage.

## Steps

1. Collect chains with `graph_query` and `sx_search`.
   - Run: `graph_query`
   - Verify: `raw-options-chain-feeds` covers multiple expiries.
2. Fit the surface with `graph_analyze`.
   - Run: `graph_analyze`
   - Verify: `implied-volatility-surface` has a smile per expiry.
3. Detect anomalies with `graph_query` and `graph_analyze`.
   - Run: `graph_query`
   - Verify: `volatility-skew-anomalies` lists the flagged contracts.
4. Propose trades with `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: `options-arbitrage-orders` are proposals only.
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
| Step 1 fails | The check did not hold: `raw-options-chain-feeds` covers multiple expiries | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `implied-volatility-surface` has a smile per expiry | Stop, read the output of `graph_analyze`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `volatility-skew-anomalies` lists the flagged contracts | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `options-arbitrage-orders` are proposals only | Review manually |
| Step 5 fails | The check did not hold: A `graph_query` returns the new nodes | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Options Feed Collector
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Fetches option chain price logs and strike parameters across multiple expiries.
Expected: `raw-options-chain-feeds`

### Step 2: Iv Surface Fitter [depends_on: options-feed-collector]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Fits an implied volatility surface and calculates volatility smiles.
Expected: `implied-volatility-surface`

### Step 3: Anomaly Detector [depends_on: iv-surface-fitter]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Identifies mispriced options contracts and volatility skew anomalies.
Expected: `volatility-skew-anomalies`

### Step 4: Arbitrage Executor [depends_on: anomaly-detector]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Proposes volatility trade executions to profit from the spreads.
Expected: `options-arbitrage-orders`

### Step 5: KG Persistence [depends_on: arbitrage-executor]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Fit fails to converge | Sparse strikes | Filter illiquid strikes and refit |
| Everything flagged anomalous | Bad quotes | Drop stale quotes and recompute |
| Orders unwanted | Proposals only | Review manually |

## Output
- Options Volatility Surface results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Options Feed Collector
- **After level 0:** Step 2 — Iv Surface Fitter
- **After level 1:** Step 3 — Anomaly Detector
- **After level 2:** Step 4 — Arbitrage Executor
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
