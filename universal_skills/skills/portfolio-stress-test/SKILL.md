---
name: portfolio-stress-test
skill_type: workflow
description: >-
  Aggregates return curves, runs historical crash scenarios, computes rate shock exposures, and compiles risk audits.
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
tags: [stress-test, crash, scenario-analysis, risk]
concept: CONCEPT:EE-011
metadata:
  spec_digest: '20cdc279b07affeea9dc92c48f8cc1d7776176d700b524b8a4447347aac0a0d2'
  version: '1.7.0'
---

# Portfolio Stress Test Workflow

**CONCEPT:EE-011**

Aggregates return curves, runs historical crash scenarios, computes rate shock exposures, and compiles risk audits.

## Steps

1. Gather historical holdings and benchmark returns with `graph_query` and `sx_search`. Verify that `historical-stress-pricing-data` covers each crisis window to be simulated.
2. Simulate returns for historical crisis events with `graph_analyze`. Verify that `crisis-returns-scenarios` has a result per scenario.
3. Apply treasury yield shocks to current pricing with `graph_query` and `graph_analyze`. Verify that `interest-rate-shock-scenarios` states the shock size used.
4. Aggregate drawdowns into a compliance scorecard with `graph_write` and `document_tools`. Verify that `stress-metrics-scorecard` includes both the crash and rate-shock results.
5. Persist the results as typed nodes and edges with `graph_write`. Verify that a follow-up `graph_query` returns the new nodes linked to existing domain entities.

### Step 1: Returns Data Crawlers
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Gathers historical holdings and benchmarks returns data.
Expected: `historical-stress-pricing-data`

### Step 2: Scenario Crash Simulator [depends_on: returns-data-crawlers]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Simulates returns during historical financial crisis events.
Expected: `crisis-returns-scenarios`

### Step 3: Interest Rate Shock [depends_on: returns-data-crawlers]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Applies simulated treasury yield spikes to active pricing metrics.
Expected: `interest-rate-shock-scenarios`

### Step 4: Stress Aggregation [depends_on: scenario-crash-simulator, interest-rate-shock]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Aggregates stress-test drawdowns into a compliance card.
Expected: `stress-metrics-scorecard`

### Step 5: KG Persistence [depends_on: stress-aggregation]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| A crisis window has no price data | The benchmark history does not reach that date | Source the missing series with `sx_search` or drop that scenario and state it in the scorecard. |
| Scorecard omits the rate shock | The shock step was not completed before aggregation | Finish the rate-shock step with `graph_analyze` and re-run the aggregation. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
| `graph_orchestrate` cannot run the DAG | arbora is unreachable | Skip the offload and execute the steps natively in dependency order as described under `## Execution`. |

## Output
- Portfolio Stress Test results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Returns Data Crawlers
- **After level 0:** Step 2 — Scenario Crash Simulator; Step 3 — Interest Rate Shock
- **After level 1:** Step 4 — Stress Aggregation
- **After level 2:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Run historical crash scenarios and rate shock exposures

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
