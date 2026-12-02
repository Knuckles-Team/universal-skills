---
name: pnl-attribution
skill_type: workflow
description: >-
  Ingest market data, backtest a supplied multi-factor strategy with Qlib, and
  render the per-factor performance breakdown in `backtest_report` as a
  formatted attribution document. Use when a researcher wants an evidence-linked
  PnL attribution report; this workflow does not place trades.
domain: finance-workflows
license: MIT
requires: []
agent: quant-workflow-orchestrator
team_config:
  name: pnl-attribution-team
  task_pattern: multi-factor backtest and PnL attribution report
  execution_mode: sequential
  specialist_ids:
    - quant-data-ingest
    - qlib-backtester
    - document-converter
tags: [finance, pnl, attribution, reporting]
concept: CONCEPT:EE-011
metadata:
  spec_digest: 'd3a71699651448fff43e5fce31cae92487f6e1d6db92d15a213c5fc236ccb937'
  version: '1.7.0'
  author: Knuckles-Team
---

# PnL Attribution Workflow

Compose the named atomic skills without adding new attribution math here.

## Inputs

Provide the multi-factor strategy definition, asset universe, and date range.

## Steps

1. Invoke `$quant-data-ingest` with the universe and date range. Verify that the result contains a non-empty `normalized_market_dataset`.
2. Invoke `$qlib-backtester` with `normalized_market_dataset` and the multi-factor strategy definition. Verify that the result contains a non-empty `backtest_report`.
3. Invoke `$document-converter` with `backtest_report`. Verify that the result contains a non-empty `attribution_document`.

### Step 0: quant-data-ingest [skill: quant-data-ingest]

Invoke `$quant-data-ingest` with the workflow inputs to ingest market
data for the universe and date range.

Expected: `normalized_market_dataset`

### Step 1: qlib-backtester [skill: qlib-backtester] [depends_on: Step 0]

Invoke `$qlib-backtester` with `normalized_market_dataset` and the
multi-factor strategy definition to produce per-factor performance.

Expected: `backtest_report`

### Step 2: document-converter [skill: document-converter] [depends_on: Step 1]

Invoke `$document-converter` with `backtest_report` to render the
per-factor breakdown as a formatted attribution document.

Expected: `attribution_document`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Ingest step returns nothing | The universe, date range or data backend is missing or misspelled | Re-check the workflow inputs against the supplied universe and date range, correct the symbol list, and re-invoke `$quant-data-ingest` with the fixed inputs |
| Per-factor performance missing | Strategy definition declares a single factor | Declare each factor separately in the strategy definition and re-invoke `$qlib-backtester` |
| Attribution document is empty | Converter received an empty `backtest_report` | Confirm Step 1 output is non-empty, and re-invoke `$document-converter` with it |

## Output

Return `backtest_report` and `attribution_document`. Does not place trades.

## Execution

- **Run first:** Step 0 — `$quant-data-ingest`.
- **After level 0:** Step 1 — `$qlib-backtester`.
- **After level 1:** Step 2 — `$document-converter`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Backtest multi-factor strategy and render attribution report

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
- `graph_orchestrate`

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
