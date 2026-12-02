---
name: market-microstructure-analysis
skill_type: workflow
description: >-
  Audits millisecond order book snapshot logs, computes VPIN metrics, decomposes spreads, and aggregates impact reports.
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
tags: [microstructure, order-book, vpin, slippage]
concept: CONCEPT:EE-011
metadata:
  spec_digest: 'ac711713ae4acf4ba0d28e2205cec9695799f404ab6e2fc797f4c515b74c4076'
  version: '1.7.0'
---

# Market Microstructure Analysis Workflow

**CONCEPT:EE-011**

Audits millisecond order book snapshot logs, computes VPIN metrics, decomposes spreads, and aggregates impact reports.

## Steps

1. Collect order book snapshots with `graph_query` and `sx_search` as `data-fetcher`. Verify that `order-book-snapshots` is non-empty and spans millisecond timestamps.
2. Compute VPIN and order flow imbalance with `graph_analyze`. Verify that `volume-toxicity-signals` holds one VPIN value per volume bucket.
3. Decompose the bid-ask spread with `graph_query` and `graph_analyze`. Verify that `decomposed-spread-metrics` splits inventory and adverse-selection components.
4. Compile the report with `graph_write` and `document_tools`. Verify that `microstructure-impact-tearsheet` contains execution-cost recommendation cards.
5. Persist the results as typed nodes with `graph_write`. Verify that a `graph_query` for the new nodes returns them linked to existing entities.

### Step 1: Book Snapshot Crawlers
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Collects millisecond order book snapshot logs.
Expected: `order-book-snapshots`

### Step 2: Flow Toxicity Calculator [depends_on: book-snapshot-crawlers]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Calculates VPIN and buy-sell order flow imbalance.
Expected: `volume-toxicity-signals`

### Step 3: Spread Decomposition [depends_on: flow-toxicity-calculator]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Decomposes bid-ask spread into inventory and adverse selection.
Expected: `decomposed-spread-metrics`

### Step 4: Impact Report [depends_on: spread-decomposition]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Compiles execution cost optimization recommendation cards.
Expected: `microstructure-impact-tearsheet`

### Step 5: KG Persistence [depends_on: impact-report]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Snapshot set is empty | The symbol or time window matched no logs | Re-run `sx_search` with a wider window and confirm the symbol, then repeat the crawl |
| VPIN values are all identical | Volume buckets too coarse | Reduce the bucket size in the `graph_analyze` call and recompute |
| KG write returns no nodes | Typed node schema missing metadata | Add the required metadata fields and repeat `graph_write` |

## Output
- Market Microstructure Analysis results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Book Snapshot Crawlers
- **After level 0:** Step 2 — Flow Toxicity Calculator
- **After level 1:** Step 3 — Spread Decomposition
- **After level 2:** Step 4 — Impact Report
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Audit order book snapshots and compute VPIN metrics

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
