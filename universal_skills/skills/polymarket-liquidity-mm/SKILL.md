---
name: polymarket-liquidity-mm
skill_type: workflow
description: Dual-sided market making with automated inventory skew balancing and
  capital recycling via position merging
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
metadata:
  spec_digest: 'c285d7ac67c6c896a51fd9cdf97c6f2c43d623a52795750986bed6242f1daab8'
  version: '1.7.0'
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

## Steps

1. Read orderbook depth and spreads for the target market via `mcp_market_data`. Verify that `bid_ask_depth` has a best bid below the best ask.
2. Measure inventory balance via `mcp_portfolio`. Verify that `inventory_weight` sums with the cash balance to the account total.
3. Compute skew offsets via `mcp_risk`. Verify that `quoting_price_offsets` lower the ask when long and raise the bid when short.
4. Place the dual-sided limit orders with `place-market-making-orders` (`mcp_orders`). Verify that `dual_limit_orders` lists one bid and one ask order id.
5. Refresh quotes with `refresh-market-making-orders` (`mcp_orders`). Verify that stale orders are cancelled and `updated_market_making_state` lists only live quotes.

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

<!-- spec:begin -->
## Goal

Dual-sided market making with inventory skew balancing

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
- `mcp_market_data`
- `mcp_portfolio`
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
