---
name: polymarket-multi-strategy-arb
description: Execute multiple Polymarket prediction strategies covering arbitrage,
  news sentiment, and traditional odds differences
metadata:
  version: '1.9.0'
  spec_digest: '1f38fe4419758b2195a0383861bddc6e5bd0056fc85bb8b0f4850e1beea2d3d7'
  version: '1.9.0'
  skill_type: workflow
  domain: finance-workflows
  tags:
  - polymarket
  - arbitrage
  - sentiment
  - odds-tracking
  requires:
  - web-search
  - mcp_market_data
  - mcp_signals
  - mcp_strategy
  - mcp_orders
---

# polymarket-multi-strategy-arb Workflow

Execute multiple Polymarket prediction strategies covering arbitrage, news sentiment, and traditional odds differences

### Step 0: mcp_market_data
Fetch current contract odds from target Polymarket outcome market
Expected: contract_odds

### Step 1: web-search [depends_on: Step 0]
Scrape and analyze news and social sentiment signals for prediction probability
Expected: sentiment_score

### Step 2: mcp_signals [depends_on: Step 0]
Retrieve pricing data from external prediction markets and traditional sportsbooks
Expected: external_market_odds

### Step 3: mcp_strategy [depends_on: Step 1, Step 2]
Compare prices across platforms to identify positive expected value (+EV) arbitrage opportunities
Expected: selected_arbitrage_target

### Step 4: mcp_orders [depends_on: Step 3]
Route execution orders to capture the pricing discrepancy
Expected: arbitrage_execution_result

<!-- spec:begin -->
## Goal

Execute multiple Polymarket prediction strategies covering arbitrage, news sentiment, and traditional odds differences

## Steps

1. Fetch current contract odds via `mcp_market_data`.
   - Run: `mcp_market_data`
   - Verify: `contract_odds` has a price for every outcome of the target market.
2. Gather news and social sentiment with `web-search`.
   - Run: `web-search`
   - Verify: `sentiment_score` cites at least one source.
3. Retrieve external prediction-market and sportsbook prices via `mcp_signals`.
   - Run: `mcp_signals`
   - Verify: `external_market_odds` matches the same event as Step 1.
4. Compare platforms with `mcp_strategy`.
   - Run: `mcp_strategy`
   - Verify: `selected_arbitrage_target` shows a positive expected value after fees.
5. Route the orders with `mcp_orders`.
   - Run: `mcp_orders`
   - Verify: `arbitrage_execution_result` shows all legs filled or cancelled together.

## Outputs

- `arbitrage_execution_result` shows all legs filled or cancelled together.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `contract_odds` has a price for every outcome of the target market | Stop, read the output of `mcp_market_data`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: `sentiment_score` cites at least one source | Stop, read the output of `web-search`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `external_market_odds` matches the same event as Step 1 | Stop, read the output of `mcp_signals`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `selected_arbitrage_target` shows a positive expected value after fees | Stop, read the output of `mcp_strategy`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: `arbitrage_execution_result` shows all legs filled or cancelled together | Stop, read the output of `mcp_orders`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Events do not match across venues | Different resolution wording or dates | Normalize the event definition manually and skip the target if the resolution criteria differ |
| Edge disappears before execution | Odds moved during analysis | Refresh `contract_odds` and rerun Step 4, and submit only if +EV remains |
| One leg fills, the other fails | Liquidity or price moved between legs | Unwind the filled leg with a market order via `mcp_orders` and record the loss |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — mcp_market_data
- **After level 0:** Step 1 — web-search; Step 2 — mcp_signals
- **After level 1:** Step 3 — mcp_strategy
- **After level 2:** Step 4 — mcp_orders

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
