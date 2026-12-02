---
name: trade-journal-analysis
skill_type: workflow
description: >-
  Execute a supplied strategy via paper trading with freqtrade to produce a trade
  execution log, then profile that log's structure and statistics. Use when a
  researcher wants a structured trade journal ready for review; this workflow
  only paper-trades and never places live orders.
domain: finance-workflows
license: MIT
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
metadata:
  spec_digest: '72c2ea092d08959657d783d9bf98b31944381930749785cff9e3a946fa7de34d'
  version: '1.7.0'
  author: Knuckles-Team
---

# Trade Journal Analysis Workflow

Compose the named atomic skills without adding new journaling logic here.

## Inputs

Provide the strategy definition, asset universe, and execution window.

## Steps

1. Paper-trade the strategy by invoking `$freqtrade-executor` with the workflow inputs. Verify that `trade_execution_log` contains executed trades.
2. Profile the log by invoking `$dataset-profiler` with `trade_execution_log`. Verify that `trade_journal_profile` has structure and statistics.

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

<!-- spec:begin -->
## Goal

Paper-trade and profile the execution log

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
