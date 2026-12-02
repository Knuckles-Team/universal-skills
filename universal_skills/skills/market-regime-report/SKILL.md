---
name: market-regime-report
skill_type: workflow
description: >-
  Ingest market data, backtest a supplied regime-classification factor set with
  Qlib, and render the results as a formatted report. Use when a researcher wants
  an evidence-linked snapshot of the current market regime; this workflow does
  not place trades or guarantee regime persistence.
domain: finance-workflows
license: MIT
requires: []
agent: quant-workflow-orchestrator
team_config:
  name: market-regime-report-team
  task_pattern: regime-factor backtest and report generation
  execution_mode: sequential
  specialist_ids:
    - quant-data-ingest
    - qlib-backtester
    - document-converter
tags: [finance, regime, reporting]
concept: CONCEPT:EE-011
metadata:
  spec_digest: 'f3416db2b13bee8fee636346323d38c2f59762842a2545c0260d5cd03346532f'
  version: '1.7.0'
  author: Knuckles-Team
---

# Market Regime Report Workflow

Compose the named atomic skills without adding forecasting logic here.

## Inputs

Provide the regime-classification factor set, asset universe, and date range.

## Steps

1. Invoke `$quant-data-ingest` with the universe and date range. Verify that the result contains a non-empty `normalized_market_dataset`.
2. Invoke `$qlib-backtester` with `normalized_market_dataset` and the regime-classification factor set. Verify that the result contains a non-empty `regime_backtest_report`.
3. Invoke `$document-converter` with `regime_backtest_report`. Verify that the result contains a non-empty `regime_report_document`.

### Step 0: quant-data-ingest [skill: quant-data-ingest]

Invoke `$quant-data-ingest` with the workflow inputs to ingest market
data for the universe and date range.

Expected: `normalized_market_dataset`

### Step 1: qlib-backtester [skill: qlib-backtester] [depends_on: Step 0]

Invoke `$qlib-backtester` with `normalized_market_dataset` and the
regime-classification factor set.

Expected: `regime_backtest_report`

### Step 2: document-converter [skill: document-converter] [depends_on: Step 1]

Invoke `$document-converter` with `regime_backtest_report` to render
it as a formatted Markdown/PDF report.

Expected: `regime_report_document`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Ingest step returns nothing | The universe, date range or data backend is missing or misspelled | Re-check the workflow inputs against the supplied universe and date range, correct the symbol list, and re-invoke `$quant-data-ingest` with the fixed inputs |
| Backtest fails to start | Factor set references fields absent from the dataset | Compare factor names against the dataset columns and fix the factor definition before re-invoking `$qlib-backtester` |
| Report renders blank | `regime_backtest_report` was empty or the wrong format | Confirm the backtest output is non-empty and request Markdown output from `$document-converter` |

## Output

Return `regime_backtest_report` and `regime_report_document`. Does not place
trades or guarantee regime persistence.

## Execution

- **Run first:** Step 0 — `$quant-data-ingest`.
- **After level 0:** Step 1 — `$qlib-backtester`.
- **After level 1:** Step 2 — `$document-converter`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Backtest regime-classification factors and render report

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
- `graph_orchestrate`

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
