---
name: regime-detection-pipeline
description: >-
  Collects pricing indicators, extracts structural features, fits Hidden Markov Model classifiers, and adapts strategy params to structural shifts.
metadata:
  version: '1.9.0'
  spec_digest: '9c700cecc6713c415815f984b5b99fbadae072b1a5192b5046b66d6ea84bac0c'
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
  tags: [regime, hmm, volatility, classification]
  concept: CONCEPT:EE-011
---

# Regime Detection Pipeline Workflow

**CONCEPT:EE-011**

Collects pricing indicators, extracts structural features, fits Hidden Markov Model classifiers, and adapts strategy params to structural shifts.

<!-- spec:begin -->
## Goal

Collects pricing indicators, extracts structural features, fits Hidden Markov Model classifiers, and adapts strategy params to structural shifts.

## Steps

1. Collect tick volumes, bid-ask spreads and rolling volatilities with `graph_query` and `sx_search`.
   - Run: `graph_query`
   - Verify: `market-regime-raw-data` spans a continuous period without gaps.
2. Normalize features and compute volatility and trend indicators with `graph_analyze`.
   - Run: `graph_analyze`
   - Verify: `structured-regime-features` has no NaN values.
3. Fit a Hidden Markov Model with `graph_query` and `graph_analyze` to classify market state.
   - Run: `graph_query`
   - Verify: `hmm-state-classifications` assigns a state to every period.
4. Modify strategy parameters from the detected state using `graph_write`.
   - Run: `graph_write`
   - Verify: `adapted-parameters-configs` records the state that triggered each change.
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
| Step 1 fails | The check did not hold: `market-regime-raw-data` spans a continuous period without gaps | Fill the gap with another `sx_search` source or trim the period to the continuous range. |
| Step 2 fails | The check did not hold: `structured-regime-features` has no NaN values | Stop, read the output of `graph_analyze`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `hmm-state-classifications` assigns a state to every period | Smooth the features with a longer rolling window and refit. |
| Step 4 fails | The check did not hold: `adapted-parameters-configs` records the state that triggered each change | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
| Step 5 fails | The check did not hold: A follow-up `graph_query` returns the new nodes linked to existing domain entities | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

### Step 1: Data Collector
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Collects tick volumes, bid-ask spreads, and rolling volatilities.
Expected: `market-regime-raw-data`

### Step 2: Feature Extractor [depends_on: data-collector]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Normalizes features and computes rolling volatility and trend indicators.
Expected: `structured-regime-features`

### Step 3: Hmm Regime Fitter [depends_on: feature-extractor]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Fits a Hidden Markov Model (HMM) to classify market state.
Expected: `hmm-state-classifications`

### Step 4: Regime Adapter [depends_on: hmm-regime-fitter]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Triggers strategy parameters modification based on the detected state.
Expected: `adapted-parameters-configs`

### Step 5: KG Persistence [depends_on: regime-adapter]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Raw data has gaps | The source skipped sessions | Fill the gap with another `sx_search` source or trim the period to the continuous range. |
| HMM fails to converge | Too many states for the data volume | Reduce the number of states in the `graph_analyze` inputs and refit. |
| States flip every period | Features are too noisy | Smooth the features with a longer rolling window and refit. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |

## Output
- Regime Detection Pipeline results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Data Collector
- **After level 0:** Step 2 — Feature Extractor
- **After level 1:** Step 3 — Hmm Regime Fitter
- **After level 2:** Step 4 — Regime Adapter
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
