---
name: factor-exposure-monitor
description: >-
  Ingest current market data and backtest a supplied, already-defined factor set
  with Qlib to surface the portfolio's present exposure to those factors. Use
  when a researcher wants an evidence-linked factor-exposure snapshot; this
  workflow does not discover new factors or place trades.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '9040f89b4ce00a445bc1374f5a7c07ffcd6c3c7630d49aae67aaa525d1868316'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
  requires: []
  agent: quant-workflow-orchestrator
  team_config:
    name: factor-exposure-monitor-team
    task_pattern: defined-factor exposure snapshot via backtest
    execution_mode: sequential
    specialist_ids:
      - quant-data-ingest
      - qlib-backtester
  tags: [finance, factors, risk, monitoring]
  concept: CONCEPT:EE-011
---

# Factor Exposure Monitor Workflow

Compose the named atomic skills without adding factor-discovery logic here.

## Inputs

Provide the factor set definition, portfolio/holdings, and date range.

<!-- spec:begin -->
## Goal

Ingest current market data and backtest a supplied, already-defined factor set with Qlib to surface the portfolio's present exposure to those factors.

## Steps

1. Ingest current market data by invoking `$quant-data-ingest` for the portfolio universe.
   - Run: `$quant-data-ingest`
   - Verify: Verify that `normalized_market_dataset` covers the requested date range.
2. Measure exposure by invoking `$qlib-backtester` with `normalized_market_dataset` and the factor set.
   - Run: `$qlib-backtester`
   - Verify: Verify that `factor_exposure_report` contains a loading for each supplied factor.

## Outputs

- Verify that `factor_exposure_report` contains a loading for each supplied factor.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that `normalized_market_dataset` covers the requested date range | Stop, read the output of `$quant-data-ingest`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Verify that `factor_exposure_report` contains a loading for each supplied factor | Verify the factor definitions are valid, add the missing factor to the factor set input and re-run Step 1 with `$qlib-backtester`. |
<!-- spec:end -->

### Step 0: quant-data-ingest [skill: quant-data-ingest]

Invoke `$quant-data-ingest` with the workflow inputs to ingest current
market data for the portfolio's universe.

Expected: `normalized_market_dataset`

### Step 1: qlib-backtester [skill: qlib-backtester] [depends_on: Step 0]

Invoke `$qlib-backtester` with `normalized_market_dataset` and the
supplied factor set to measure exposure.

Expected: `factor_exposure_report`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Dataset has gaps | Ticker missing from the source | Correct the ticker list, then re-invoke `$quant-data-ingest` with the corrected universe list and re-run Step 0. |
| A factor is missing from the report | Factor definition not supplied | Verify the factor definitions are valid, add the missing factor to the factor set input and re-run Step 1 with `$qlib-backtester`. |
| Request to find new factors | Out of scope | Decline, as this workflow only measures supplied factors. |

## Output

Return `factor_exposure_report`. Does not discover new factors or place trades.

## Execution

- **Run first:** Step 0 — `$quant-data-ingest`.
- **After level 0:** Step 1 — `$qlib-backtester`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
