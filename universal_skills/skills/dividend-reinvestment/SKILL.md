---
name: dividend-reinvestment
description: >-
  Audits cash dividend payouts, fits target weight deficits, sizes reinvestment lots, and executes trades.
metadata:
  version: '1.9.0'
  spec_digest: 'a8c9bc1b45d2615822c0f0260bf8fccab665456f91030195f5c5807bdb259b67'
  version: '1.9.0'
  skill_type: workflow
  domain: finance-workflows
  agent: quant_analyst
  team_config:
    name: quantitative_trading_team
    task_pattern: quantitative analysis and financial computation
    execution_mode: parallel
    specialist_ids:
      - data-fetcher
      - compute-engine
      - risk-assessor
      - report-generator
    tool_assignments:
      data-fetcher: [graph_query, sx_search]
      compute-engine: [graph_analyze]
      risk-assessor: [graph_query, graph_analyze]
      report-generator: [graph_write, document_tools]
  tags: [dividend, reinvestment, allocation, accounting]
  concept: CONCEPT:EE-011
---

# Dividend Reinvestment Workflow

**CONCEPT:EE-011**

Audits cash dividend payouts, fits target weight deficits, sizes reinvestment lots, and executes trades.

<!-- spec:begin -->
## Goal

Audits cash dividend payouts, fits target weight deficits, sizes reinvestment lots, and executes trades.

## Steps

1. Audit dividend receipts with the `data-fetcher` agent using `graph_query` and `sx_search`.
   - Run: `data-fetcher`
   - Verify: Verify that `dividend-ledger-receipts` lists at least one cash dividend payout with an amount and date.
2. Solve target weights with the `compute-engine` agent using `graph_analyze`.
   - Run: `compute-engine`
   - Verify: Verify that `reinvestment-weight-adjustments` names each under-allocated holding with its weight deficit.
3. Size buy lots with the `risk-assessor` agent using `graph_query` and `graph_analyze`.
   - Run: `risk-assessor`
   - Verify: Verify that the total cost in `sized-dividend-orders` does not exceed the dividend cash balance.
4. Execute the trades with the `report-generator` agent using `graph_write` and `document_tools`.
   - Run: `report-generator`
   - Verify: Verify that `dividend-reinvestment-logs` records each order with updated lot holdings.
5. Persist results to the Knowledge Graph with `graph_write`.
   - Run: `graph_write`
   - Verify: Verify that a `graph_query` for the new typed nodes returns the reinvestment records linked to their domain entities.

## Outputs

- Verify that a `graph_query` for the new typed nodes returns the reinvestment records linked to their domain entities.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that `dividend-ledger-receipts` lists at least one cash dividend payout with an amount and date | Widen the dividend date range, re-run `graph_query` with the correct account and re-invoke the auditor (Step 1), and stop the workflow if no payout exists. |
| Step 2 fails | The check did not hold: Verify that `reinvestment-weight-adjustments` names each under-allocated holding with its weight deficit | Adjust the target weights or use a fallback allocation, then re-run Step 2. |
| Step 3 fails | The check did not hold: Verify that the total cost in `sized-dividend-orders` does not exceed the dividend cash balance | Re-run the order lot sizing step with fresh quotes from `sx_search` before any trade is executed. |
| Step 4 fails | The check did not hold: Verify that `dividend-reinvestment-logs` records each order with updated lot holdings | Stop, read the output of `report-generator`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that a `graph_query` for the new typed nodes returns the reinvestment records linked to their domain entities | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: Dividend Payment Auditor
**Agent**: `data-fetcher`
**Tools**: `graph_query, sx_search`

Checks account ledger events and flags cash dividend payouts.
Expected: `dividend-ledger-receipts`

### Step 2: Target Allocation Solver [depends_on: dividend-payment-auditor]
**Agent**: `compute-engine`
**Tools**: `graph_analyze`

Resolves active weights to find under-allocated target holdings.
Expected: `reinvestment-weight-adjustments`

### Step 3: Order Lot Sizing [depends_on: target-allocation-solver]
**Agent**: `risk-assessor`
**Tools**: `graph_query, graph_analyze`

Calculates standard buy order lots matching the cash balance.
Expected: `sized-dividend-orders`

### Step 4: Reinvest Order Runner [depends_on: order-lot-sizing]
**Agent**: `report-generator`
**Tools**: `graph_write, document_tools`

Executes trades and logs updated lot holdings parameters.
Expected: `dividend-reinvestment-logs`

### Step 5: KG Persistence [depends_on: reinvest-order-runner]
**Agent**: `report-generator`
**Tools**: `graph_write`

Persist workflow results as nodes and edges in the Knowledge Graph.
Create appropriate typed nodes with metadata and link to existing domain entities.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No dividend receipts found | Ledger events missing for the period or wrong account queried | Widen the dividend date range, re-run `graph_query` with the correct account and re-invoke the auditor (Step 1), and stop the workflow if no payout exists. |
| Target allocation solver fails | Target weights are infeasible or holdings data is incomplete | Adjust the target weights or use a fallback allocation, then re-run Step 2. |
| Sized orders exceed available cash | Lot sizing used stale prices | Re-run the order lot sizing step with fresh quotes from `sx_search` before any trade is executed. |
| Trade execution fails | Broker or exchange endpoint rejected the order | Read the error in `dividend-reinvestment-logs`, retry with a corrected order size or switch to a limit order, and re-submit only the failed lots. |

## Output
- Dividend Reinvestment results persisted in KG
- Structured report (MD/PDF)
- Audit trail with timestamps and agent attributions

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — Dividend Payment Auditor
- **After level 0:** Step 2 — Target Allocation Solver
- **After level 1:** Step 3 — Order Lot Sizing
- **After level 2:** Step 4 — Reinvest Order Runner
- **After level 3:** Step 5 — KG Persistence

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
