---
name: polymarket-liquidity-mm
description: Dual-sided market making with automated inventory skew balancing and
  capital recycling via position merging
metadata:
  version: '1.9.0'
  spec_digest: '1e95cde80102698575613865c8a5391f2b095910e3df08c16d136756a644772d'
  version: '1.9.0'
  skill_type: workflow
  domain: finance-workflows
  tags:
  - polymarket
  - market-making
  - inventory-skew
  - merger
  requires:
  - mcp_market_data
  - mcp_portfolio
  - mcp_risk
  - mcp_orders
---

# polymarket-liquidity-mm Workflow

Dual-sided market making with automated inventory skew balancing and capital recycling via position merging

### Step 0: mcp_market_data
Monitor target market orderbook depth and calculate best bid/ask spreads
Expected: bid_ask_depth

### Step 1: mcp_portfolio [depends_on: Step 0]
Analyze active token inventory and portfolio balance ratio
Expected: inventory_weight

### Step 2: mcp_risk [depends_on: Step 1]
Compute inventory skew quoting offsets (lower ask if long, higher bid if short)
Expected: quoting_price_offsets

### Step 3: place-market-making-orders [skill: mcp_orders] [depends_on: Step 2]
Place dual-sided limit orders on target market to capture spread
Expected: dual_limit_orders

### Step 4: refresh-market-making-orders [skill: mcp_orders] [depends_on: Step 3]
Cancel stale or out-of-range quotes and dynamically adjust offsets based on volatility
Expected: updated_market_making_state

<!-- spec:begin -->
## Goal

Dual-sided market making with automated inventory skew balancing and capital recycling via position merging

## Steps

1. Read orderbook depth and spreads for the target market via `mcp_market_data`.
   - Run: `mcp_market_data`
   - Verify: `bid_ask_depth` has a best bid below the best ask.
2. Measure inventory balance via `mcp_portfolio`.
   - Run: `mcp_portfolio`
   - Verify: `inventory_weight` sums with the cash balance to the account total.
3. Compute skew offsets via `mcp_risk`.
   - Run: `mcp_risk`
   - Verify: `quoting_price_offsets` lower the ask when long and raise the bid when short.
4. Place the dual-sided limit orders with `place-market-making-orders` (`mcp_orders`).
   - Run: `place-market-making-orders`
   - Verify: `dual_limit_orders` lists one bid and one ask order id.
5. Refresh quotes with `refresh-market-making-orders` (`mcp_orders`).
   - Run: `refresh-market-making-orders`
   - Verify: Stale orders are cancelled and `updated_market_making_state` lists only live quotes.

## Outputs

- Stale orders are cancelled and `updated_market_making_state` lists only live quotes.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `bid_ask_depth` has a best bid below the best ask | Stop, read the output of `mcp_market_data`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `inventory_weight` sums with the cash balance to the account total | Stop, read the output of `mcp_portfolio`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `quoting_price_offsets` lower the ask when long and raise the bid when short | Stop, read the output of `mcp_risk`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `dual_limit_orders` lists one bid and one ask order id | Stop, read the output of `place-market-making-orders`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Stale orders are cancelled and `updated_market_making_state` lists only live quotes | List open orders with `mcp_orders`, cancel by id explicitly, then repeat Step 5 |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Crossed quotes rejected | Offsets pushed the bid above the ask | Clamp offsets to the spread from Step 1 and replace the orders |
| Inventory drifts one-sided | Fills on one side outpace the skew | Widen the skew in `mcp_risk` and merge opposing positions to recycle capital |
| Stale orders remain after refresh | Cancel call failed or id mismatch | List open orders with `mcp_orders`, cancel by id explicitly, then repeat Step 5 |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — mcp_market_data
- **After level 0:** Step 1 — mcp_portfolio
- **After level 1:** Step 2 — mcp_risk
- **After level 2:** Step 3 — place-market-making-orders
- **After level 3:** Step 4 — refresh-market-making-orders

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
