---
name: polymarket-whale-copy-trading
skill_type: workflow
description: Mirror leaderboard whale wallet trades in real-time syncing activity
  to a local database ledger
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
metadata:
  spec_digest: 'bc9c17c89ee26906bbefc4c8aa5355568094ed6d3d538405c1a87a72559c709c'
  version: '1.7.0'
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

## Steps

1. Poll the tracked wallet addresses via `mcp_signals`. Verify that `whale_trade_event` contains a wallet, market, side and size.
2. Record the detection with `record-detected-trade` (`database-tools`). Verify that a query on the trades table returns exactly one row for the event id.
3. Size the copy trade with `mcp_risk`. Verify that `validated_trade_sizing` stays within the balance and allocation percentage.
4. Place the mirrored order via `mcp_orders`. Verify that `submitted_copy_order` has an order id and status.
5. Update the ledger with `record-copy-execution` (`database-tools`). Verify that the row now holds the execution price and order status.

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

<!-- spec:begin -->
## Goal

Mirror whale wallet trades to local ledger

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
- `mcp_signals`
- `mcp_risk`
- `mcp_orders`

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
