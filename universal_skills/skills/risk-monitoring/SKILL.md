---
name: risk-monitoring
description: >-
  Continuous risk surveillance on cron schedule.
  Checks drawdown, daily loss, regime shifts, and circuit breakers.
metadata:
  version: '1.9.0'
  spec_digest: '67635d080641ed29f649d6b0d7b65b4ace60ecbc983accb98ea25ba4110c5f92'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:EE-011'
  domain: finance-workflows
  skill_type: workflow
  tags: [finance, risk, monitoring, cron]
  team_config: trading_department
  agent: risk_compliance_officer
  cron:
    minute: "0,5,10,15,20,25,30,35,40,45,50,55"
    enabled: true
    timezone: "America/New_York"
    max_concurrent: 1
---
# Risk Monitoring Workflow (Cron: every 5 minutes)

<!-- spec:begin -->
## Goal

Continuous risk surveillance on cron schedule.

## Steps

1. Pull open positions with `emerald_exchange_get_positions()`.
   - Run: `emerald_exchange_get_positions()`
   - Verify: The call returns a position list (empty is valid) and not an error payload.
2. Evaluate limits with `emerald_risk_drawdown_check()` and `emerald_risk_daily_loss_check(daily_pnl=...)`.
   - Run: `emerald_risk_drawdown_check()`
   - Verify: Both return a numeric risk score that you record.
3. Check for regime shifts with `emerald_signals_regime()`.
   - Run: `emerald_signals_regime()`
   - Verify: The response carries the KS-test result and a timestamp.
4. Halt trading with `emerald_orders_halt()` only when any score is at or above 1.0.
   - Run: `emerald_orders_halt()`
   - Verify: A halt call is followed by a position or order status read showing trading halted.
5. Persist the snapshot with `graph_write(action="add_node", node_type="RiskSnapshot", ...)`.
   - Run: `graph_write(action="add_node", node_type="RiskSnapshot", ...)`
   - Verify: `graph_query` for `MATCH (r:RiskSnapshot) RETURN r ORDER BY r.timestamp DESC LIMIT 1` returns the new node.

## Outputs

- `graph_query` for `MATCH (r:RiskSnapshot) RETURN r ORDER BY r.timestamp DESC LIMIT 1` returns the new node.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The call returns a position list (empty is valid) and not an error payload | Treat the cycle as unverified, do not report a clean snapshot, and alert the `risk_compliance_officer` agent to restore the backend |
| Step 2 fails | The check did not hold: Both return a numeric risk score that you record | Call `emerald_orders_halt()` immediately, then persist the snapshot with the breach flagged |
| Step 3 fails | The check did not hold: The response carries the KS-test result and a timestamp | Call `emerald_orders_halt()` immediately, then persist the snapshot with the breach flagged |
| Step 4 fails | The check did not hold: A halt call is followed by a position or order status read showing trading halted | Stop, read the output of `emerald_orders_halt()`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: `graph_query` for `MATCH (r:RiskSnapshot) RETURN r ORDER BY r.timestamp DESC LIMIT 1` returns the new node | Keep the metrics in the run output, and write the missing `RiskSnapshot` once `graph_query` answers again |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `emerald_exchange_get_positions` errors | The exchange backend is unreachable or credentials expired | Treat the cycle as unverified, do not report a clean snapshot, and alert the `risk_compliance_officer` agent to restore the backend |
| A check returns a score of 1.0 or more | A drawdown, daily-loss or regime threshold is breached | Call `emerald_orders_halt()` immediately, then persist the snapshot with the breach flagged |
| `graph_write` fails to store the snapshot | The KG is unreachable | Keep the metrics in the run output, and write the missing `RiskSnapshot` once `graph_query` answers again |
| Two runs overlap | A cycle exceeded the 5-minute cron interval | Rely on `max_concurrent: 1` and investigate the slow tool call from its timing in the run trace |

## Workflow Execution Steps

### Step 1: portfolio-scan
Query active positions from exchange backend.
Tool: `emerald_exchange_get_positions()`

### Step 2: drawdown-check
Check portfolio drawdown against configured limits.
Tool: `emerald_risk_drawdown_check()`

### Step 3: daily-loss-check
Check daily P&L against loss limits.
Tool: `emerald_risk_daily_loss_check(daily_pnl=...)`

### Step 4: regime-check
Check for regime shifts using KS-test.
Tool: `emerald_signals_regime()`

### Step 5: circuit-breaker
If ANY threshold is breached, halt trading immediately.
Tool: `emerald_orders_halt()` if risk score >= 1.0

### Step 6: kg-persist
Store RiskSnapshot node in KG with timestamp and metrics.
Tool: `graph_write(action="add_node", node_type="RiskSnapshot", ...)`

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — portfolio-scan; Step 2 — drawdown-check; Step 3 — daily-loss-check; Step 4 — regime-check; Step 5 — circuit-breaker; Step 6 — kg-persist

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
