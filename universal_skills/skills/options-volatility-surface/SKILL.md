---
name: options-volatility-surface
skill_type: workflow
description: >-
  Fetches multi-expiry options chain price metrics, fits implied volatility surface curves, and identifies skew arbitrage.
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
metadata:
  spec_digest: '34032b2d9195fbd384ed51fe8043412275dc6ef57c1a5c005f9162991b00a22b'
  version: '1.7.0'
---

# Options Volatility Surface Workflow

**CONCEPT:EE-011**

Fetches multi-expiry options chain price metrics, fits implied volatility surface curves, and identifies skew arbitrage.

## Steps

1. Collect chains with `graph_query` and `sx_search`. Verify that `raw-options-chain-feeds` covers multiple expiries.
2. Fit the surface with `graph_analyze`. Verify that `implied-volatility-surface` has a smile per expiry.
3. Detect anomalies with `graph_query` and `graph_analyze`. Verify that `volatility-skew-anomalies` lists the flagged contracts.
4. Propose trades with `graph_write` and `document_tools`. Verify that `options-arbitrage-orders` are proposals only.
5. Persist results with `graph_write`. Verify that a `graph_query` returns the new nodes.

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

<!-- spec:begin -->
## Goal

Fetch options chains and fit volatility surface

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
