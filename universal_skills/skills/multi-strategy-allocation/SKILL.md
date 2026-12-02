---
name: multi-strategy-allocation
skill_type: workflow
description: >-
  Ingest market data, backtest a supplied set of candidate strategies with Qlib,
  and run the TradingAgents swarm debate to vet the backtested evidence as input
  to an allocation decision. Use when a researcher wants evidence-linked support
  for weighting multiple strategies; this workflow does not execute the
  allocation or place trades.
domain: finance-workflows
license: MIT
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
metadata:
  spec_digest: '398a5c891604bd12302de8180b1aaf92d1271be7c073bf09bb2e937add32eaa8'
  version: '1.7.0'
  author: Knuckles-Team
---

# Multi-Strategy Allocation Workflow

Compose the named atomic skills without adding execution logic here.

## Inputs

Provide the candidate strategy definitions, asset universe, and date range.

## Steps

1. Invoke `$quant-data-ingest` with the universe and date range. Verify that the result contains a non-empty `normalized_market_dataset`.
2. Invoke `$qlib-backtester` with `normalized_market_dataset` and each candidate strategy definition. Verify that the result contains a non-empty `strategy_backtest_reports`.
3. Invoke `$trading-debate` with `strategy_backtest_reports`. Verify that the result contains a non-empty `allocation_evidence_verdict`.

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

<!-- spec:begin -->
## Goal

Backtest multiple strategies and debate allocation evidence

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
