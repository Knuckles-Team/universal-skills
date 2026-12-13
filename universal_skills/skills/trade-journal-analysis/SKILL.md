---
name: trade-journal-analysis
description: >-
  Execute a supplied strategy via paper trading with freqtrade to produce a trade
  execution log, then profile that log's structure and statistics. Use when a
  researcher wants a structured trade journal ready for review; this workflow
  only paper-trades and never places live orders.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '19df1795ca37742298605e01a1f8a9307d890b024e6c934eecfd13711a69643e'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: finance-workflows
  requires: []
  agent: quant-workflow-orchestrator
  team_config:
    name: trade-journal-analysis-team
    task_pattern: paper-trade execution log profiling
    execution_mode: sequential
    specialist_ids:
      - freqtrade-executor
      - dataset-profiler
  tags: [finance, execution, journal]
  concept: CONCEPT:EE-011
---

# Trade Journal Analysis Workflow

Compose the named atomic skills without adding new journaling logic here.

## Inputs

Provide the strategy definition, asset universe, and execution window.

<!-- spec:begin -->
## Goal

Execute a supplied strategy via paper trading with freqtrade to produce a trade execution log, then profile that log's structure and statistics.

## Steps

1. Paper-trade the strategy by invoking `$freqtrade-executor` with the workflow inputs.
   - Run: `$freqtrade-executor`
   - Verify: `trade_execution_log` contains executed trades.
2. Profile the log by invoking `$dataset-profiler` with `trade_execution_log`.
   - Run: `$dataset-profiler`
   - Verify: `trade_journal_profile` has structure and statistics.

## Outputs

- `trade_journal_profile` has structure and statistics.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `trade_execution_log` contains executed trades | Widen the window or check the strategy entry rules and re-invoke `$freqtrade-executor`. |
| Step 2 fails | The check did not hold: `trade_journal_profile` has structure and statistics | Widen the window or check the strategy entry rules and re-invoke `$freqtrade-executor`. |
<!-- spec:end -->

### Step 0: freqtrade-executor [skill: freqtrade-executor]

Invoke `$freqtrade-executor` with the workflow inputs to paper-trade
the strategy and produce a trade execution log.

Expected: `trade_execution_log`

### Step 1: dataset-profiler [skill: dataset-profiler] [depends_on: Step 0]

Invoke `$dataset-profiler` with `trade_execution_log` to produce a
structural and statistical profile.

Expected: `trade_journal_profile`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `trade_execution_log` is empty | No signals in the window | Widen the window or check the strategy entry rules and re-invoke `$freqtrade-executor`. |
| Profiler rejects the log | Unexpected schema | Export the log in the format `$dataset-profiler` documents and re-invoke it. |
| A live order appears | `dry_run` is disabled | Stop and set `dry_run` to true in the freqtrade config. |

## Output

Return `trade_execution_log` and `trade_journal_profile`. Only paper-trades;
never places live orders.

## Execution

- **Run first:** Step 0 — `$freqtrade-executor`.
- **After level 0:** Step 1 — `$dataset-profiler`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
