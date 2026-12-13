---
name: market-regime-report
description: >-
  Ingest market data, backtest a supplied regime-classification factor set with
  Qlib, and render the results as a formatted report. Use when a researcher wants
  an evidence-linked snapshot of the current market regime; this workflow does
  not place trades or guarantee regime persistence.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '37261d290c85ec3ba23efa06d875426e22843c9a8313f053512824ccbfe2983b'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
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
---

# Market Regime Report Workflow

Compose the named atomic skills without adding forecasting logic here.

## Inputs

Provide the regime-classification factor set, asset universe, and date range.

<!-- spec:begin -->
## Goal

Ingest market data, backtest a supplied regime-classification factor set with Qlib, and render the results as a formatted report.

## Steps

1. Invoke `$quant-data-ingest` with the universe and date range.
   - Run: `$quant-data-ingest`
   - Verify: The result contains a non-empty `normalized_market_dataset`.
2. Invoke `$qlib-backtester` with `normalized_market_dataset` and the regime-classification factor set.
   - Run: `$qlib-backtester`
   - Verify: The result contains a non-empty `regime_backtest_report`.
3. Invoke `$document-converter` with `regime_backtest_report`.
   - Run: `$document-converter`
   - Verify: The result contains a non-empty `regime_report_document`.

## Outputs

- The result contains a non-empty `regime_report_document`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The result contains a non-empty `normalized_market_dataset` | Re-check the workflow inputs against the supplied universe and date range, correct the symbol list, and re-invoke `$quant-data-ingest` with the fixed inputs |
| Step 2 fails | The check did not hold: The result contains a non-empty `regime_backtest_report` | Confirm the backtest output is non-empty and request Markdown output from `$document-converter` |
| Step 3 fails | The check did not hold: The result contains a non-empty `regime_report_document` | Confirm the backtest output is non-empty and request Markdown output from `$document-converter` |
<!-- spec:end -->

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
