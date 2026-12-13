---
name: polymarket-whale-copy-trading
description: Mirror leaderboard whale wallet trades in real-time syncing activity
  to a local database ledger
metadata:
  version: '1.9.0'
  spec_digest: '45bff07e316ba4f769e8d572857be7fe9aff42b2a2389388e4d51161e26a8469'
  version: '1.9.0'
  skill_type: workflow
  domain: finance-workflows
  tags:
  - polymarket
  - copy-trading
  - whale-tracking
  - supabase
  requires:
  - database-tools
  - mcp_signals
  - mcp_risk
  - mcp_orders
---

# polymarket-whale-copy-trading Workflow

Mirror leaderboard whale wallet trades in real-time syncing activity to a local database ledger

### Step 0: mcp_signals
Poll target top-performing Polymarket trader wallet addresses
Expected: whale_trade_event

### Step 1: record-detected-trade [skill: database-tools] [depends_on: Step 0]
Sync detected whale trade activity to local Supabase database to avoid duplication
Expected: synced_database_record

### Step 2: mcp_risk [depends_on: Step 1]
Validate copy trades against local balance constraints and capital allocation percentages
Expected: validated_trade_sizing

### Step 3: mcp_orders [depends_on: Step 2]
Mirror the target trade by placing corresponding buy/sell orders via the CLOB client
Expected: submitted_copy_order

### Step 4: record-copy-execution [skill: database-tools] [depends_on: Step 3]
Update Supabase historical trade ledger with local execution prices and order status
Expected: updated_ledger_record

<!-- spec:begin -->
## Goal

Mirror leaderboard whale wallet trades in real-time syncing activity to a local database ledger

## Steps

1. Poll the tracked wallet addresses via `mcp_signals`.
   - Run: `mcp_signals`
   - Verify: `whale_trade_event` contains a wallet, market, side and size.
2. Record the detection with `record-detected-trade` (`database-tools`).
   - Run: `record-detected-trade`
   - Verify: A query on the trades table returns exactly one row for the event id.
3. Size the copy trade with `mcp_risk`.
   - Run: `mcp_risk`
   - Verify: `validated_trade_sizing` stays within the balance and allocation percentage.
4. Place the mirrored order via `mcp_orders`.
   - Run: `mcp_orders`
   - Verify: `submitted_copy_order` has an order id and status.
5. Update the ledger with `record-copy-execution` (`database-tools`).
   - Run: `record-copy-execution`
   - Verify: The row now holds the execution price and order status.

## Outputs

- The row now holds the execution price and order status.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `whale_trade_event` contains a wallet, market, side and size | Stop, read the output of `mcp_signals`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: A query on the trades table returns exactly one row for the event id | Check for the existing row from Step 2 before sizing, and cancel the extra order |
| Step 3 fails | The check did not hold: `validated_trade_sizing` stays within the balance and allocation percentage | Review the limits in `mcp_risk` and skip the event if capital is insufficient |
| Step 4 fails | The check did not hold: `submitted_copy_order` has an order id and status | Check for the existing row from Step 2 before sizing, and cancel the extra order |
| Step 5 fails | The check did not hold: The row now holds the execution price and order status | Verify credentials with `database-tools`, then rewrite the row from the saved order result |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Duplicate copy orders | Event not deduplicated in the database | Check for the existing row from Step 2 before sizing, and cancel the extra order |
| Trade sized to zero | Allocation cap or balance too low | Review the limits in `mcp_risk` and skip the event if capital is insufficient |
| Ledger update fails | Database connection or schema error | Verify credentials with `database-tools`, then rewrite the row from the saved order result |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — mcp_signals
- **After level 0:** Step 1 — record-detected-trade
- **After level 1:** Step 2 — mcp_risk
- **After level 2:** Step 3 — mcp_orders
- **After level 3:** Step 4 — record-copy-execution

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
