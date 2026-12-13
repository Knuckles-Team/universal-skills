---
name: qlib-backtester
description: Execute rigorous backtesting on alpha factors using Qlib.
metadata:
  version: '1.9.0'
  spec_digest: '205d8febce3b9877cc04b599fe600d33562dd2ea1d03b52f43a4124563b594f9'
  version: '1.9.0'
  domain: finance
  skill_type: skill
---

# Qlib Backtester Skill

Use this skill to submit an `evaluate_alpha` action via `graph_analyze` or `run_qlib_backtest` via `graph_orchestrate`.

<!-- spec:begin -->
## Goal

Execute rigorous backtesting on alpha factors using Qlib.

## Steps

1. Receive the hypothesis and alpha signals as an `evaluate_alpha` payload.
   - Run: `evaluate_alpha`
   - Verify: The request names the factor expression, instrument universe and date range.
2. Formulate the Qlib dataset configuration.
   - Run: `python3 -c "import qlib"`
   - Verify: `python3 -c "import qlib"` succeeds and the config's start and end dates fall inside available data.
3. Submit the request via `graph_analyze` with the `evaluate_alpha` action or `graph_orchestrate` with `run_qlib_backtest`.
   - Run: `graph_analyze`
   - Verify: The call returns a run id.
4. Extract `Sharpe`, `IC` and `Return` from the result.
   - Run: `Sharpe`
   - Verify: All three metrics are numeric and not NaN.
5. Write a `BacktestResult` to the KG with `graph_write(action="add_node", node_type="BacktestResult", ...)` linked to the Alpha factor.
   - Run: `BacktestResult`
   - Verify: With `graph_query` that the node and its link are returned.

## Outputs

- With `graph_query` that the node and its link are returned.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The request names the factor expression, instrument universe and date range | Narrow the dates to the available range and resubmit |
| Step 2 fails | The check did not hold: `python3 -c "import qlib"` succeeds and the config's start and end dates fall inside available data | Install `pyqlib` on the node or route the request to the data-science node |
| Step 3 fails | The check did not hold: The call returns a run id | Narrow the dates to the available range and resubmit |
| Step 4 fails | The check did not hold: All three metrics are numeric and not NaN | Stop, read the output of `Sharpe`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: With `graph_query` that the node and its link are returned | Look up the Alpha node id with `graph_query` and add the edge explicitly |
<!-- spec:end -->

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
