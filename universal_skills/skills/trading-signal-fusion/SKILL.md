---
name: trading-signal-fusion
description: >-
  Ingest market data and run the TradingAgents swarm debate to vet and fuse a
  supplied set of candidate trading signals, then backtest the fused signal with
  Qlib. Use when a researcher wants evidence-linked fusion of multiple candidate
  signals into one backtested view; this workflow does not place trades.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'b96d9d948f8d78ca4fb48922fe548c4e1f063c4d1e6b4e5ca7c768f16558ba49'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
  requires: []
  agent: quant-workflow-orchestrator
  team_config:
    name: trading-signal-fusion-team
    task_pattern: swarm-debated signal fusion and backtest
    execution_mode: sequential
    specialist_ids:
      - quant-data-ingest
      - trading-debate
      - qlib-backtester
  tags: [finance, signals, backtesting]
  concept: CONCEPT:EE-011
---

# Trading Signal Fusion Workflow

Compose the named atomic skills without adding new fusion math here.

## Inputs

Provide the candidate signal definitions, asset universe, and date range.

<!-- spec:begin -->
## Goal

Ingest market data and run the TradingAgents swarm debate to vet and fuse a supplied set of candidate trading signals, then backtest the fused signal with Qlib.

## Steps

1. Ingest data by invoking `$quant-data-ingest` with the universe and date range.
   - Run: `$quant-data-ingest`
   - Verify: `normalized_market_dataset` is returned.
2. Fuse signals by invoking `$trading-debate` with the dataset and signal definitions.
   - Run: `$trading-debate`
   - Verify: `fused_signal_verdict` is returned.
3. Backtest by invoking `$qlib-backtester` with the dataset and verdict.
   - Run: `$qlib-backtester`
   - Verify: `backtest_report` contains return and risk metrics.

## Outputs

- `backtest_report` contains return and risk metrics.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `normalized_market_dataset` is returned | Stop, read the output of `$quant-data-ingest`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `fused_signal_verdict` is returned | Provide full signal definitions and re-invoke `$trading-debate`. |
| Step 3 fails | The check did not hold: `backtest_report` contains return and risk metrics | Check `normalized_market_dataset` for the fields `$qlib-backtester` needs and re-ingest. |
<!-- spec:end -->

### Step 0: quant-data-ingest [skill: quant-data-ingest]

Invoke `$quant-data-ingest` with the workflow inputs to ingest market
data for the universe and date range.

Expected: `normalized_market_dataset`

### Step 1: trading-debate [skill: trading-debate] [depends_on: Step 0]

Invoke `$trading-debate` with `normalized_market_dataset` and the
candidate signal definitions to vet and fuse them via the TradingAgents swarm
debate.

Expected: `fused_signal_verdict`

### Step 2: qlib-backtester [skill: qlib-backtester] [depends_on: Step 1]

Invoke `$qlib-backtester` with `normalized_market_dataset` and
`fused_signal_verdict` to backtest the fused signal.

Expected: `backtest_report`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Dataset is empty | Symbols or dates mismatch the source | Correct the universe and range and re-invoke `$quant-data-ingest`. |
| Debate gives no verdict | Candidate signals are undefined | Provide full signal definitions and re-invoke `$trading-debate`. |
| Backtest errors out | Dataset lacks required fields | Check `normalized_market_dataset` for the fields `$qlib-backtester` needs and re-ingest. |

## Output

Return `fused_signal_verdict` and `backtest_report`. Does not place trades.

## Execution

- **Run first:** Step 0 — `$quant-data-ingest`.
- **After level 0:** Step 1 — `$trading-debate`.
- **After level 1:** Step 2 — `$qlib-backtester`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
