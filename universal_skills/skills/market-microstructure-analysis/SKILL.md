---
name: market-microstructure-analysis
description: >-
  Audits millisecond order book snapshot logs, computes VPIN metrics, decomposes spreads, and aggregates impact reports.
metadata:
  version: '1.9.0'
  spec_digest: '8601668a5d964099cd5dfc4184675d99cb3af0497cbd1daf31abbc7cd616e157'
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
  tags: [microstructure, order-book, vpin, slippage]
  concept: CONCEPT:EE-011
---

# Market Microstructure Analysis Workflow

**CONCEPT:EE-011**

Audits millisecond order book snapshot logs, computes VPIN metrics, decomposes spreads, and aggregates impact reports.

<!-- spec:begin -->
## Goal

Audits millisecond order book snapshot logs, computes VPIN metrics, decomposes spreads, and aggregates impact reports.

## Steps

1. Collect order book snapshots with `graph_query` and `sx_search` as `data-fetcher`.
   - Run: `graph_query`
   - Verify: `order-book-snapshots` is non-empty and spans millisecond timestamps.
2. Compute VPIN and order flow imbalance with `graph_analyze`.
   - Run: `graph_analyze`
   - Verify: `volume-toxicity-signals` holds one VPIN value per volume bucket.
3. Decompose the bid-ask spread with `graph_query` and `graph_analyze`.
   - Run: `graph_query`
   - Verify: `decomposed-spread-metrics` splits inventory and adverse-selection components.
4. Compile the report with `graph_write` and `document_tools`.
   - Run: `graph_write`
   - Verify: `microstructure-impact-tearsheet` contains execution-cost recommendation cards.
5. Persist the results as typed nodes with `graph_write`.
   - Run: `graph_write`
   - Verify: A `graph_query` for the new nodes returns them linked to existing entities.

## Outputs

- A `graph_query` for the new nodes returns them linked to existing entities.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `order-book-snapshots` is non-empty and spans millisecond timestamps | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `volume-toxicity-signals` holds one VPIN value per volume bucket | Reduce the bucket size in the `graph_analyze` call and recompute |
| Step 3 fails | The check did not hold: `decomposed-spread-metrics` splits inventory and adverse-selection components | Stop, read the output of `graph_query`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `microstructure-impact-tearsheet` contains execution-cost recommendation cards | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: A `graph_query` for the new nodes returns them linked to existing entities | Add the required metadata fields and repeat `graph_write` |
<!-- spec:end -->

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
