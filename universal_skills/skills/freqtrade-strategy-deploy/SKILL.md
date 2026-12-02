---
name: freqtrade-strategy-deploy
skill_type: workflow
description: >-
  Scaffolds standard-compliant Python strategy files for Freqtrade, runs parallel hyperparameter optimizations, dry-runs them, and elevates to live webhook monitoring.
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
metadata:
  spec_digest: '0d4696feb4a0fe37c7c8e8985cad37aa38ed28e32440b9fa439cdd50675a7144'
  version: '1.7.0'
---

# Freqtrade Strategy Deploy Workflow

**CONCEPT:EE-011**

Scaffolds standard-compliant Python strategy files for Freqtrade, runs parallel hyperparameter optimizations, dry-runs them, and elevates to live webhook monitoring.

## Steps

1. Code the strategy with the `data-fetcher` agent using `graph_query` and `sx_search`. Verify that `freqtrade-strategy-file` passes `python3 -m py_compile` on the strategy file.
2. Tune parameters with the `compute-engine` agent running `freqtrade hyperopt`. Verify that `optimized-hyperparameters` lists the best epoch results.
3. Dry-run with the `risk-assessor` agent using `graph_analyze`. Verify that `dry-run-stability-metrics` shows a connected exchange and no errors.
4. Enable live trading with the `report-generator` agent using `graph_write`. Verify that `live-deployment-logs` shows the Telegram webhook registered.
5. Persist results with `graph_write`. Verify that `graph_query` returns the new strategy node.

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
| Hyperopt finds no result | Too few epochs or no data | Download data with `freqtrade download-data` and increase epochs before rerunning. |
| Dry run disconnects | Bad exchange keys or network | Re-check the exchange configuration and do not elevate to live until the dry run is stable. |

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

<!-- spec:begin -->
## Goal

Freqtrade strategy scaffold, optimize, dry-run, live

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
- 004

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
