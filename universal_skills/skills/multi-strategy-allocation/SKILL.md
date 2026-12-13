---
name: multi-strategy-allocation
description: >-
  Ingest market data, backtest a supplied set of candidate strategies with Qlib,
  and run the TradingAgents swarm debate to vet the backtested evidence as input
  to an allocation decision. Use when a researcher wants evidence-linked support
  for weighting multiple strategies; this workflow does not execute the
  allocation or place trades.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '4b95daa76e4014aca4b7c243b472986e349a2c42d98f168d8c5ad6acd363a573'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
  requires: []
  agent: quant-workflow-orchestrator
  team_config:
    name: multi-strategy-allocation-team
    task_pattern: multi-strategy backtest and vetted allocation evidence
    execution_mode: sequential
    specialist_ids:
      - quant-data-ingest
      - qlib-backtester
      - trading-debate
  tags: [finance, allocation, backtesting]
  concept: CONCEPT:EE-011
---

# Multi-Strategy Allocation Workflow

Compose the named atomic skills without adding execution logic here.

## Inputs

Provide the candidate strategy definitions, asset universe, and date range.

<!-- spec:begin -->
## Goal

Ingest market data, backtest a supplied set of candidate strategies with Qlib, and run the TradingAgents swarm debate to vet the backtested evidence as input to an allocation decision.

## Steps

1. Invoke `$quant-data-ingest` with the universe and date range.
   - Run: `$quant-data-ingest`
   - Verify: The result contains a non-empty `normalized_market_dataset`.
2. Invoke `$qlib-backtester` with `normalized_market_dataset` and each candidate strategy definition.
   - Run: `$qlib-backtester`
   - Verify: The result contains a non-empty `strategy_backtest_reports`.
3. Invoke `$trading-debate` with `strategy_backtest_reports`.
   - Run: `$trading-debate`
   - Verify: The result contains a non-empty `allocation_evidence_verdict`.

## Outputs

- The result contains a non-empty `allocation_evidence_verdict`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The result contains a non-empty `normalized_market_dataset` | Re-check the workflow inputs against the supplied universe and date range, correct the symbol list, and re-invoke `$quant-data-ingest` with the fixed inputs |
| Step 2 fails | The check did not hold: The result contains a non-empty `strategy_backtest_reports` | Identify the missing strategy in `strategy_backtest_reports`, fix its definition, and re-invoke `$qlib-backtester` for that strategy |
| Step 3 fails | The check did not hold: The result contains a non-empty `allocation_evidence_verdict` | Pass the complete `strategy_backtest_reports` set to `$trading-debate` |
<!-- spec:end -->

### Step 0: quant-data-ingest [skill: quant-data-ingest]

Invoke `$quant-data-ingest` with the workflow inputs to ingest market
data for the universe and date range.

Expected: `normalized_market_dataset`

### Step 1: qlib-backtester [skill: qlib-backtester] [depends_on: Step 0]

Invoke `$qlib-backtester` with `normalized_market_dataset` and each
candidate strategy definition.

Expected: `strategy_backtest_reports`

### Step 2: trading-debate [skill: trading-debate] [depends_on: Step 1]

Invoke `$trading-debate` with `strategy_backtest_reports` to vet the
relative evidence via the TradingAgents swarm debate.

Expected: `allocation_evidence_verdict`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Ingest step returns nothing | The universe, date range or data backend is missing or misspelled | Re-check the workflow inputs against the supplied universe and date range, correct the symbol list, and re-invoke `$quant-data-ingest` with the fixed inputs |
| Only some strategies produce reports | One definition is malformed | Identify the missing strategy in `strategy_backtest_reports`, fix its definition, and re-invoke `$qlib-backtester` for that strategy |
| Verdict ignores a strategy | Reports were truncated before the debate | Pass the complete `strategy_backtest_reports` set to `$trading-debate` |

## Output

Return `strategy_backtest_reports` and `allocation_evidence_verdict`. Does not
execute the allocation or place trades.

## Execution

- **Run first:** Step 0 — `$quant-data-ingest`.
- **After level 0:** Step 1 — `$qlib-backtester`.
- **After level 1:** Step 2 — `$trading-debate`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
