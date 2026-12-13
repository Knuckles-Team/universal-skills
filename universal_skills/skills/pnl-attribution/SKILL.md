---
name: pnl-attribution
description: >-
  Ingest market data, backtest a supplied multi-factor strategy with Qlib, and
  render the per-factor performance breakdown in `backtest_report` as a
  formatted attribution document. Use when a researcher wants an evidence-linked
  PnL attribution report; this workflow does not place trades.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '64dec2c2bb154b7a29c0dfabf19b27c32879e07012618e80193e296e6015d297'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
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
---

# PnL Attribution Workflow

Compose the named atomic skills without adding new attribution math here.

## Inputs

Provide the multi-factor strategy definition, asset universe, and date range.

<!-- spec:begin -->
## Goal

Ingest market data, backtest a supplied multi-factor strategy with Qlib, and render the per-factor performance breakdown in `backtest_report` as a formatted attribution document.

## Steps

1. Invoke `$quant-data-ingest` with the universe and date range.
   - Run: `$quant-data-ingest`
   - Verify: The result contains a non-empty `normalized_market_dataset`.
2. Invoke `$qlib-backtester` with `normalized_market_dataset` and the multi-factor strategy definition.
   - Run: `$qlib-backtester`
   - Verify: The result contains a non-empty `backtest_report`.
3. Invoke `$document-converter` with `backtest_report`.
   - Run: `$document-converter`
   - Verify: The result contains a non-empty `attribution_document`.

## Outputs

- The result contains a non-empty `attribution_document`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The result contains a non-empty `normalized_market_dataset` | Re-check the workflow inputs against the supplied universe and date range, correct the symbol list, and re-invoke `$quant-data-ingest` with the fixed inputs |
| Step 2 fails | The check did not hold: The result contains a non-empty `backtest_report` | Declare each factor separately in the strategy definition and re-invoke `$qlib-backtester` |
| Step 3 fails | The check did not hold: The result contains a non-empty `attribution_document` | Confirm Step 1 output is non-empty, and re-invoke `$document-converter` with it |
<!-- spec:end -->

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
