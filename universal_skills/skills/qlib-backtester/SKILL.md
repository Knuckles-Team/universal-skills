---
name: qlib-backtester
domain: finance
skill_type: skill
description: Execute rigorous backtesting on alpha factors using Qlib.
metadata:
  spec_digest: 'eca0c451cd69d1b95aaf5408823abe9609a90e8fc706db45a82037f18fc9e36a'
  version: '1.7.0'
---

# Qlib Backtester Skill

Use this skill to submit an `evaluate_alpha` action via `graph_analyze` or `run_qlib_backtest` via `graph_orchestrate`.

## Steps

1. Receive the hypothesis and alpha signals as an `evaluate_alpha` payload. Verify that the request names the factor expression, instrument universe and date range.
2. Formulate the Qlib dataset configuration. Verify that `python3 -c "import qlib"` succeeds and the config's start and end dates fall inside available data.
3. Submit the request via `graph_analyze` with the `evaluate_alpha` action or `graph_orchestrate` with `run_qlib_backtest`. Verify that the call returns a run id.
4. Extract `Sharpe`, `IC` and `Return` from the result. Verify that all three metrics are numeric and not NaN.
5. Write a `BacktestResult` to the KG with `graph_write(action="add_node", node_type="BacktestResult", ...)` linked to the Alpha factor. Verify with `graph_query` that the node and its link are returned.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Backtest returns empty metrics | Date range or universe has no data | Narrow the dates to the available range and resubmit |
| `import qlib` fails | Qlib is not installed on the executing node | Install `pyqlib` on the node or route the request to the data-science node |
| `BacktestResult` not linked to the factor | The factor node id was missing from the write | Look up the Alpha node id with `graph_query` and add the edge explicitly |


1. Receive hypothesis and alpha signals.
2. Formulate Qlib dataset configuration.
3. Submit backtesting request.
4. Extract performance metrics (Sharpe Ratio, IC, Return).
5. Update Knowledge Graph with `BacktestResult` connected to the Alpha factor.

<!-- spec:begin -->
## Goal

Execute rigorous backtesting on alpha factors using Qlib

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
- `graph_query`
- `graph_orchestrate`
- `graph_analyze`
- `graph_write`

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
