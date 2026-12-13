---
name: portfolio-rebalance
description: >-
  Periodic portfolio rebalancing: Optimize → Compare → Execute.
  Supports MVO, Risk Parity, and Black-Litterman optimization.
metadata:
  version: '1.9.0'
  spec_digest: '47824c0da0871db9a943085a9067dd517444ed6c46ffdcde9488a330f5c7040b'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
  domain: finance-workflows
  skill_type: workflow
  tags: [finance, portfolio, rebalance, optimization]
  team_config: trading_department
  agent: chief_trading_officer
  cron:
    minute: "0"
    hour: "9"
    weekday: "1"
    enabled: true
    timezone: "America/New_York"
    max_concurrent: 1
---
# Portfolio Rebalance Workflow (Cron: Monday 9AM ET)

## Workflow Execution Steps

### Step 1: fetch-positions
Get current portfolio state from exchange.
Tool: `emerald_exchange_get_positions()` + `emerald_exchange_get_account()`

### Step 2: optimize
Run portfolio optimization (MVO/Risk-Parity/Black-Litterman).
Tool: Route to `data-science-mcp` for heavy optimization compute.

### Step 3: attribution
Brinson decomposition of recent performance.
Tool: Route to meristem `profit_attribution.py`.

### Step 4: generate-trades
Compute rebalancing trade list from target vs current weights.

### Step 5: risk-check
Pre-trade risk validation on all rebalancing trades.
Tool: `emerald_risk_drawdown_check()`

### Step 6: execute
Submit rebalancing orders (paper mode default).
Tool: `emerald_orders_submit(...)` for each trade.

<!-- spec:begin -->
## Goal

Periodic portfolio rebalancing: Optimize → Compare → Execute.

## Steps

1. Pull the live state with `emerald_exchange_get_positions()` and `emerald_exchange_get_account()`.
   - Run: `emerald_exchange_get_positions()`
   - Verify: Positions and account equity are non-empty.
2. Optimize target weights (MVO, Risk Parity or Black-Litterman) through `data-science-mcp`.
   - Run: `data-science-mcp`
   - Verify: The target weights sum to 1.0.
3. Run Brinson attribution through `profit_attribution.py`.
   - Run: `profit_attribution.py`
   - Verify: The allocation and selection effects sum to the excess return.
4. Compute the trade list from target versus current weights into `trades.json`.
   - Run: `trades.json`
   - Verify: The post-trade weights match the targets within tolerance.
5. Validate the trades with `emerald_risk_drawdown_check()`.
   - Run: `emerald_risk_drawdown_check()`
   - Verify: Every trade passes the drawdown limit.
6. Submit orders using `emerald_orders_submit(...)` in paper mode.
   - Run: `emerald_orders_submit(...)`
   - Verify: Each order returns an id and status.

## Outputs

- Each order returns an id and status.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Positions and account equity are non-empty | Stop, read the output of `emerald_exchange_get_positions()`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The target weights sum to 1.0 | Stop, read the output of `data-science-mcp`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The allocation and selection effects sum to the excess return | Stop, read the output of `profit_attribution.py`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The post-trade weights match the targets within tolerance | Stop, read the output of `trades.json`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Every trade passes the drawdown limit | Reduce trade sizes or drop the offending trades, then rerun the check |
| Step 6 fails | The check did not hold: Each order returns an id and status | Stop, read the output of `emerald_orders_submit(...)`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Optimizer fails to converge | Singular covariance matrix or too little history | Lengthen the return window or switch to Risk Parity in the `data-science-mcp` request |
| Drawdown check blocks trades | Projected drawdown exceeds the limit | Reduce trade sizes or drop the offending trades, then rerun the check |
| Order submission errors | Exchange credentials or market closed | Confirm account access with `emerald_exchange_get_account()` and resubmit when the market is open |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — fetch-positions; Step 2 — optimize; Step 3 — attribution; Step 4 — generate-trades; Step 5 — risk-check; Step 6 — execute

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
