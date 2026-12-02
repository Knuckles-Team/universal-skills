---
name: trading-signal-fusion
skill_type: workflow
description: >-
  Ingest market data and run the TradingAgents swarm debate to vet and fuse a
  supplied set of candidate trading signals, then backtest the fused signal with
  Qlib. Use when a researcher wants evidence-linked fusion of multiple candidate
  signals into one backtested view; this workflow does not place trades.
domain: finance-workflows
license: MIT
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
metadata:
  spec_digest: '85f38af92c4055c8723bf6f925931c2e3eb5cf9b1d73e8a0b61a0c2e8402970d'
  version: '1.7.0'
  author: Knuckles-Team
---

# Trading Signal Fusion Workflow

Compose the named atomic skills without adding new fusion math here.

## Inputs

Provide the candidate signal definitions, asset universe, and date range.

## Steps

1. Ingest data by invoking `$quant-data-ingest` with the universe and date range. Verify that `normalized_market_dataset` is returned.
2. Fuse signals by invoking `$trading-debate` with the dataset and signal definitions. Verify that `fused_signal_verdict` is returned.
3. Backtest by invoking `$qlib-backtester` with the dataset and verdict. Verify that `backtest_report` contains return and risk metrics.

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

<!-- spec:begin -->
## Goal

Swarm-debate signal fusion and backtest

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
