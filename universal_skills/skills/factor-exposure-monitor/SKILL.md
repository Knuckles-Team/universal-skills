---
name: factor-exposure-monitor
skill_type: workflow
description: >-
  Ingest current market data and backtest a supplied, already-defined factor set
  with Qlib to surface the portfolio's present exposure to those factors. Use
  when a researcher wants an evidence-linked factor-exposure snapshot; this
  workflow does not discover new factors or place trades.
domain: finance-workflows
license: MIT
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
metadata:
  spec_digest: '87fd33e586bc06ed7d1e57287ff604dcbf1f50b5d6fa6fcfcba823dbcd02e5ea'
  version: '1.7.0'
  author: Knuckles-Team
---

# Factor Exposure Monitor Workflow

Compose the named atomic skills without adding factor-discovery logic here.

## Inputs

Provide the factor set definition, portfolio/holdings, and date range.

## Steps

1. Ingest current market data by invoking `$quant-data-ingest` for the portfolio universe. Verify that `normalized_market_dataset` covers the requested date range.
2. Measure exposure by invoking `$qlib-backtester` with `normalized_market_dataset` and the factor set. Verify that `factor_exposure_report` contains a loading for each supplied factor.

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
| Dataset has gaps | Ticker missing from the source | Re-invoke `$quant-data-ingest` with the corrected universe list. |
| A factor is missing from the report | Factor definition not supplied | Add the factor to the factor set input and rerun `$qlib-backtester`. |
| Request to find new factors | Out of scope | Decline, as this workflow only measures supplied factors. |

## Output

Return `factor_exposure_report`. Does not discover new factors or place trades.

## Execution

- **Run first:** Step 0 — `$quant-data-ingest`.
- **After level 0:** Step 1 — `$qlib-backtester`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Factor exposure snapshot via backtest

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
