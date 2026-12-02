---
name: volatility-forecast-project
skill_type: workflow
description: >-
  Build the volatility-forecasting portfolio project: fit GARCH models to forecast
  daily volatility, compare the forecast against realized volatility, evaluate the
  fit, and publish a GitHub repo. This is literally what risk desks do.
domain: finance-workflows
agent: risk_analyst
team_config: trading_department
tags: [quant, volatility, garch, risk, forecasting, portfolio, workflow]
metadata:
  spec_digest: 'e6e80ff021e6e3c08c6fade99f51680558a85808170a2ed13a4401c7e0049ce2'
  version: '1.7.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
---

# Volatility Forecasting Project Workflow

Project 3 of the quant portfolio. Forecast daily volatility with GARCH and grade
it against realized vol. See `quant-career-docs/reference/ml-for-finance.md` and
the Risk Analyst persona.

## Steps

1. Pull prices with yfinance and compute daily returns with `data-science-mcp`. Verify that `daily-returns` has no missing values.
2. Fit GARCH(1,1) with the `arch` library. Verify that the fit summary shows converged estimates.
3. Produce out-of-sample forecasts and align them to realized volatility. Verify that `forecast-realized-pairs` has matching dates.
4. Evaluate with `RMSE` and `QLIKE`. Verify that both metrics are reported along with where the model under- or over-predicts.
5. Publish the repo with README, plots and metrics via `gh repo create`. Verify that `github-repo-url` opens the repo.
6. Persist the project using `graph_write`. Verify that a `graph_query` returns the new nodes.

### Step 1: fetch-price-data
**Agent**: `quant_developer`
**Tools**: `data-science-mcp`

Pull historical prices via yfinance and compute daily returns.
Expected: `daily-returns`

### Step 2: fit-garch [depends_on: Step 1]
**Agent**: `risk_analyst`

Fit a GARCH(1,1) (or variant) model to the return series using the `arch` library.
Capture conditional-volatility estimates.
Expected: `garch-volatility-forecast`

### Step 3: forecast-vs-realized [depends_on: Step 2]
**Agent**: `risk_analyst`

Produce out-of-sample volatility forecasts and align them against realized
volatility (e.g. rolling standard deviation of returns).
Expected: `forecast-realized-pairs`

### Step 4: evaluate [depends_on: Step 3]
**Agent**: `risk_analyst`

Evaluate forecast accuracy (e.g. RMSE, QLIKE). State where the model under- or
over-predicts — honest analysis.
Expected: `forecast-evaluation`

### Step 5: github-publish [depends_on: Step 4]
**Agent**: `quant_developer`

Publish a GitHub repo with README, forecast-vs-realized plots, evaluation metrics,
clean code, and an honest "what didn't work" section.
Expected: `github-repo-url`

### Step 6: kg-persist [depends_on: Step 5]
**Agent**: `risk_analyst`
**Tools**: `graph_write`

Persist the project and evaluation metrics as typed nodes linked to the portfolio.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| GARCH fit does not converge | Returns not scaled | Multiply returns by 100 or change the model variant and refit. |
| yfinance returns no data | Bad ticker or rate limit | Check the ticker symbol and retry with a different date range. |
| Forecast and realized misalign | Different date index | Reindex both series to the same dates before evaluating. |

## Output
- A GARCH volatility forecaster graded against realized vol
- A published GitHub portfolio repo

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — fetch-price-data
- **After level 0:** Step 2 — fit-garch
- **After level 1:** Step 3 — forecast-vs-realized
- **After level 2:** Step 4 — evaluate
- **After level 3:** Step 5 — github-publish
- **After level 4:** Step 6 — kg-persist

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Build GARCH volatility forecasting portfolio project

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_write`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
