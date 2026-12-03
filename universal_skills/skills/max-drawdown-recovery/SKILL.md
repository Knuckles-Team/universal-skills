---
name: max-drawdown-recovery
description: >-
  Ingest market data, backtest a supplied strategy to surface its maximum-drawdown
  episodes, and run the TradingAgents swarm debate to vet a candidate recovery
  hypothesis for the observed drawdown. Use when a researcher wants
  evidence-linked drawdown analysis and a vetted recovery hypothesis; this
  workflow does not place trades or guarantee recovery.
license: MIT
metadata:
  version: '1.7.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
  requires: []
  agent: quant-workflow-orchestrator
  team_config:
    name: max-drawdown-recovery-team
    task_pattern: drawdown backtest and vetted recovery-hypothesis debate
    execution_mode: sequential
    specialist_ids:
      - quant-data-ingest
      - qlib-backtester
      - trading-debate
  tags: [finance, risk, drawdown]
  concept: CONCEPT:EE-011
---

# Max Drawdown Recovery Workflow

Compose the named atomic skills without adding execution logic here.

## Inputs

Provide the strategy definition, asset universe, date range, and the candidate
recovery hypothesis to vet.

## Steps

1. Invoke `$quant-data-ingest` with the universe and date range. Verify that the result contains a non-empty `normalized_market_dataset`.
2. Invoke `$qlib-backtester` with `normalized_market_dataset` and the strategy definition. Verify that the result contains a non-empty `backtest_report`.
3. Invoke `$trading-debate` with `backtest_report` and the candidate recovery hypothesis. Verify that the result contains a non-empty `recovery_hypothesis_verdict`.

### Step 0: quant-data-ingest [skill: quant-data-ingest]

Invoke `$quant-data-ingest` with the workflow inputs to ingest market
data for the universe and date range.

Expected: `normalized_market_dataset`

### Step 1: qlib-backtester [skill: qlib-backtester] [depends_on: Step 0]

Invoke `$qlib-backtester` with `normalized_market_dataset` and the
strategy definition to surface drawdown episodes.

Expected: `backtest_report`

### Step 2: trading-debate [skill: trading-debate] [depends_on: Step 1]

Invoke `$trading-debate` with `backtest_report` and the candidate
recovery hypothesis to run the TradingAgents swarm debate.

Expected: `recovery_hypothesis_verdict`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Ingest step returns nothing | The universe, date range or data backend is missing or misspelled | Re-check the workflow inputs against the supplied universe and date range, correct the symbol list, and re-invoke `$quant-data-ingest` with the fixed inputs |
| No drawdown episodes surfaced | Date range too short or strategy never trades | Widen the date range or review the strategy definition, and re-run `$qlib-backtester` |
| Debate returns no verdict | Hypothesis was not stated or `backtest_report` was empty | Supply the hypothesis as an explicit sentence and pass the full `backtest_report` to `$trading-debate` |

## Output

Return `backtest_report` and `recovery_hypothesis_verdict`. Does not place
trades or guarantee recovery.

## Execution

- **Run first:** Step 0 — `$quant-data-ingest`.
- **After level 0:** Step 1 — `$qlib-backtester`.
- **After level 1:** Step 2 — `$trading-debate`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
