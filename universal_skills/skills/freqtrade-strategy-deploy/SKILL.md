---
name: freqtrade-strategy-deploy
description: >-
  Scaffolds standard-compliant Python strategy files for Freqtrade, runs parallel hyperparameter optimizations, dry-runs them, and elevates to live webhook monitoring.
metadata:
  version: '1.9.0'
  spec_digest: 'cf9117bb821cbec8c0dcb6362144f7ab675efd0ae14620d4095c4afac06d9a8e'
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
  tags: [freqtrade, deploy, hyperopt, automation]
  concept: CONCEPT:EE-011
---

# Freqtrade Strategy Deploy Workflow

**CONCEPT:EE-011**

Scaffolds standard-compliant Python strategy files for Freqtrade, runs parallel hyperparameter optimizations, dry-runs them, and elevates to live webhook monitoring.

<!-- spec:begin -->
## Goal

Scaffolds standard-compliant Python strategy files for Freqtrade, runs parallel hyperparameter optimizations, dry-runs them, and elevates to live webhook monitoring.

## Steps

1. Code the strategy with the `data-fetcher` agent using `graph_query` and `sx_search`.
   - Run: `data-fetcher`
   - Verify: Verify that `freqtrade-strategy-file` passes `python3 -m py_compile` on the strategy file.
2. Tune parameters with the `compute-engine` agent running `freqtrade hyperopt`.
   - Run: `compute-engine`
   - Verify: Verify that `optimized-hyperparameters` lists the best epoch results.
3. Dry-run with the `risk-assessor` agent using `graph_analyze`.
   - Run: `risk-assessor`
   - Verify: Verify that `dry-run-stability-metrics` shows a connected exchange and no errors.
4. Enable live trading with the `report-generator` agent using `graph_write`.
   - Run: `report-generator`
   - Verify: Verify that `live-deployment-logs` shows the Telegram webhook registered.
5. Persist results with `graph_write`.
   - Run: `graph_write`
   - Verify: Verify that `graph_query` returns the new strategy node.

## Outputs

- Verify that `graph_query` returns the new strategy node.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that `freqtrade-strategy-file` passes `python3 -m py_compile` on the strategy file | Stop, read the output of `data-fetcher`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Verify that `optimized-hyperparameters` lists the best epoch results | Stop, read the output of `compute-engine`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify that `dry-run-stability-metrics` shows a connected exchange and no errors | Stop, read the output of `risk-assessor`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Verify that `live-deployment-logs` shows the Telegram webhook registered | Stop, read the output of `report-generator`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that `graph_query` returns the new strategy node | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Strategy Coder
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Code a syntax-valid Freqtrade python strategy subclass.
Expected: `freqtrade-strategy-file`

### Step 2: Hyperparameter Tuner [depends_on: strategy-coder]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Run Freqtrade hyperopt parameter sweeps in parallel.
Expected: `optimized-hyperparameters`

### Step 3: Dry Run Verify [depends_on: hyperparameter-tuner]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Deploy to dry-run container stack and assert correct connection states.
Expected: `dry-run-stability-metrics`

### Step 4: Live Enable Trigger [depends_on: dry-run-verify]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Elevate to live exchange endpoints and register with Telegram webhook.
Expected: `live-deployment-logs`

### Step 5: KG Persistence [depends_on: live-enable-trigger]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Strategy fails to import | Syntax error or missing base class | Run `python3 -m py_compile` on the file, fix the error and regenerate. |
| Hyperopt finds no result | Too few epochs or no data | Download data with `freqtrade download-data` and increase epochs or relax the search space before rerunning. |
| Dry run disconnects | Bad exchange keys or network | Re-check the exchange configuration, fix the strategy logic if the dry run reports errors, re-run the dry run, and do not elevate to live until the dry run is stable. |

## Output
- Freqtrade Strategy Deploy results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Strategy Coder
- **After level 0:** Step 2 — Hyperparameter Tuner
- **After level 1:** Step 3 — Dry Run Verify
- **After level 2:** Step 4 — Live Enable Trigger
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
