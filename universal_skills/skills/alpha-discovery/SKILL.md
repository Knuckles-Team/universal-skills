---
name: alpha-discovery
description: >-
  Automated alpha mining: Scan market data → Generate factors → Score → Fuse signals.
metadata:
  version: '1.9.0'
  spec_digest: 'e0511354603054131f677eb4f97acc2ac1dd48329f80c82c97721934b3c4d071'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
  domain: finance-workflows
  skill_type: workflow
  tags: [finance, alpha, signals, research]
  team_config: trading_department
  agent: quant_research_analyst
---
# Alpha Discovery Workflow

## Workflow Execution Steps

### Step 1: data-ingest
Fetch market data for target universe.
Tool: `emerald_exchange_get_historical(symbol=..., period="1y")`

### Step 2: feature-engineering [depends_on: data-ingest]
Generate alpha factors with IC/IR scoring.
Tool: `emerald_signals_alpha(ticker=...)`

### Step 3: regime-detection [depends_on: data-ingest]
Classify current market regime (Bull/Bear/Sideways/Crisis).
Tool: `emerald_signals_regime(ticker=...)`

### Step 4: signal-fusion [depends_on: feature-engineering, regime-detection]
Bayesian fusion of all signal sources.
Tool: `emerald_signals_fuse(ticker=...)`

### Step 5: kg-persist [depends_on: signal-fusion]
Store AlphaFactor and TradingSignal nodes in KG.
Tool: `graph_write(action="add_node", node_type="AlphaFactor", ...)`

<!-- spec:begin -->
## Goal

Automated alpha mining: Scan market data → Generate factors → Score → Fuse signals.

## Steps

1. Fetch the universe data with `emerald_exchange_get_historical(symbol=..., period="1y")`.
   - Run: `emerald_exchange_get_historical(symbol=..., period="1y")`
   - Verify: Verify that the response contains rows for every symbol requested.
2. Score alpha factors with `emerald_signals_alpha(ticker=...)`.
   - Run: `emerald_signals_alpha(ticker=...)`
   - Verify: Verify that each factor carries IC and IR values.
3. Classify the regime with `emerald_signals_regime(ticker=...)`.
   - Run: `emerald_signals_regime(ticker=...)`
   - Verify: Verify that the result is one of Bull, Bear, Sideways or Crisis.
4. Fuse the signals with `emerald_signals_fuse(ticker=...)`.
   - Run: `emerald_signals_fuse(ticker=...)`
   - Verify: Verify that the output has one fused signal per ticker.
5. Persist results with `graph_write(action="add_node", node_type="AlphaFactor", ...)`.
   - Run: `graph_write(action="add_node", node_type="AlphaFactor", ...)`
   - Verify: Verify that a read-back such as `graph_query` returns the new `AlphaFactor` and `TradingSignal` nodes.

## Outputs

- Verify that a read-back such as `graph_query` returns the new `AlphaFactor` and `TradingSignal` nodes.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the response contains rows for every symbol requested | Check the symbol spelling and re-call `emerald_exchange_get_historical` with a shorter `period` such as `3mo`. |
| Step 2 fails | The check did not hold: Verify that each factor carries IC and IR values | Re-run steps 2 and 3 for that ticker before calling `emerald_signals_fuse`. |
| Step 3 fails | The check did not hold: Verify that the result is one of Bull, Bear, Sideways or Crisis | Re-run steps 2 and 3 for that ticker before calling `emerald_signals_fuse`. |
| Step 4 fails | The check did not hold: Verify that the output has one fused signal per ticker | Stop, read the output of `emerald_signals_fuse(ticker=...)`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that a read-back such as `graph_query` returns the new `AlphaFactor` and `TradingSignal` nodes | Confirm the arbora MCP server responds, and use the exact `AlphaFactor` / `TradingSignal` node types. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Historical data call returns empty | Wrong symbol or period, or the market-data connector is down | Check the symbol spelling and re-call `emerald_exchange_get_historical` with a shorter `period` such as `3mo`. |
| Fusion has too few inputs | Alpha or regime step failed for the ticker | Re-run steps 2 and 3 for that ticker before calling `emerald_signals_fuse`. |
| `graph_write` is rejected | arbora unreachable or node_type not in the ontology | Confirm the arbora MCP server responds, and use the exact `AlphaFactor` / `TradingSignal` node types. |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first:** Step 1 — data-ingest
- **After level 0 (in parallel):** Step 2 — feature-engineering; Step 3 — regime-detection
- **After level 1:** Step 4 — signal-fusion
- **After level 2:** Step 5 — kg-persist

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
