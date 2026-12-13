---
name: overnight-research
description: >-
  Unattended overnight research loop: Generate → Backtest → Debate → Report.
metadata:
  version: '1.9.0'
  spec_digest: 'f167e8ac38cee05d1ecd6bebff314407e4d5f82c7387104bce365bdbdf6508ba'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
  domain: finance-workflows
  skill_type: workflow
  tags: [finance, research, overnight, automation]
  team_config: trading_department
  agent: quant_research_analyst
  cron:
    minute: "0"
    hour: "22"
    enabled: true
    timezone: "America/New_York"
    max_concurrent: 1
---
# Overnight Research Workflow (Cron: 10PM ET daily)

## Workflow Execution Steps

### Step 1: hypothesis-generation
Generate N hypotheses from KG signals and market data.
Tool: `emerald_signals_alpha()` + KG research query.

### Step 2: batch-backtest
Run all hypotheses through qlib backtest queue on GPU node.
Tool: Route to `data-science-mcp` for batch execution.

### Step 3: debate-winners
Debate top-performing hypotheses via trading swarm.
Tool: `graph_orchestrate(action="start_debate", task=top_hypothesis)`

### Step 4: kg-persist
Store validated strategies and research results in KG.
Tool: `graph_write(action="add_node", node_type="BacktestResult", ...)`

### Step 5: report
Generate research report with rankings and recommendations.

<!-- spec:begin -->
## Goal

Unattended overnight research loop: Generate → Backtest → Debate → Report.

## Steps

1. Generate the hypotheses from KG signals by calling `emerald_signals_alpha()` plus a KG research query.
   - Run: `emerald_signals_alpha()`
   - Verify: The result holds at least one hypothesis with a name and signal definition before continuing.
2. Backtest every hypothesis by routing the batch to `data-science-mcp`.
   - Run: `data-science-mcp`
   - Verify: Each hypothesis has a returned metrics record (Sharpe, return) and none are left queued.
3. Debate the top performers with `graph_orchestrate(action="start_debate", task=top_hypothesis)`.
   - Run: `graph_orchestrate(action="start_debate", task=top_hypothesis)`
   - Verify: The debate output names a keep or reject verdict per hypothesis.
4. Persist the validated strategies with `graph_write(action="add_node", node_type="BacktestResult", ...)`.
   - Run: `graph_write(action="add_node", node_type="BacktestResult", ...)`
   - Verify: A `graph_query` for `BacktestResult` nodes returns the new entries.
5. Write the ranked research report with recommendations.
   - Run: `BacktestResult`
   - Verify: Every persisted `BacktestResult` appears in the report's ranking table.

## Outputs

- Every persisted `BacktestResult` appears in the report's ranking table.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The result holds at least one hypothesis with a name and signal definition before continuing | Stop, read the output of `emerald_signals_alpha()`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Each hypothesis has a returned metrics record (Sharpe, return) and none are left queued | Check the MCP server health, restart the backtest batch on the CPU fallback node, and rerun Step 2 only for hypotheses without results |
| Step 3 fails | The check did not hold: The debate output names a keep or reject verdict per hypothesis | Resubmit with `task` set to the ranked top hypothesis text from Step 2 output |
| Step 4 fails | The check did not hold: A `graph_query` for `BacktestResult` nodes returns the new entries | Inspect the error, add the missing properties, and rewrite the node; fall back to native step execution if arbora is down |
| Step 5 fails | The check did not hold: Every persisted `BacktestResult` appears in the report's ranking table | Inspect the error, add the missing properties, and rewrite the node; fall back to native step execution if arbora is down |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Backtest queue never returns | GPU node or `data-science-mcp` is unreachable | Check the MCP server health, restart the backtest batch on the CPU fallback node, and rerun Step 2 only for hypotheses without results |
| Debate returns no verdict | `graph_orchestrate` start_debate lacked the top hypothesis payload | Resubmit with `task` set to the ranked top hypothesis text from Step 2 output |
| `BacktestResult` write rejected | Node properties missing required fields or arbora unreachable | Inspect the error, add the missing properties, and rewrite the node; fall back to native step execution if arbora is down |
| Cron run overlaps previous night | `max_concurrent` is 1 and the prior run is still active | Inspect the running workflow and cancel or wait for it, then let the next scheduled run proceed |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — hypothesis-generation; Step 2 — batch-backtest; Step 3 — debate-winners; Step 4 — kg-persist; Step 5 — report

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
