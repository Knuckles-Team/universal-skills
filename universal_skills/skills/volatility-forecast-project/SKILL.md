---
name: volatility-forecast-project
description: >-
  Build the volatility-forecasting portfolio project: fit GARCH models to forecast
  daily volatility, compare the forecast against realized volatility, evaluate the
  fit, and publish a GitHub repo. This is literally what risk desks do.
metadata:
  version: '1.9.0'
  spec_digest: '2e727f39431e1ecb4f9654a5bbab296bd26950b1fc593c689d409dc4a956daf7'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
  skill_type: workflow
  domain: finance-workflows
  agent: risk_analyst
  team_config: trading_department
  tags: [quant, volatility, garch, risk, forecasting, portfolio, workflow]
---

# Volatility Forecasting Project Workflow

Project 3 of the quant portfolio. Forecast daily volatility with GARCH and grade
it against realized vol. See `quant-career-docs/reference/ml-for-finance.md` and
the Risk Analyst persona.

<!-- spec:begin -->
## Goal

Build the volatility-forecasting portfolio project: fit GARCH models to forecast daily volatility, compare the forecast against realized volatility, evaluate the fit, and publish a GitHub repo.

## Steps

1. Pull prices with yfinance and compute daily returns with `data-science-mcp`.
   - Run: `data-science-mcp`
   - Verify: `daily-returns` has no missing values.
2. Fit GARCH(1,1) with the `arch` library.
   - Run: `arch`
   - Verify: The fit summary shows converged estimates.
3. Produce out-of-sample forecasts and align them to realized volatility.
   - Run: `forecast-realized-pairs`
   - Verify: `forecast-realized-pairs` has matching dates.
4. Evaluate with `RMSE` and `QLIKE`.
   - Run: `RMSE`
   - Verify: Both metrics are reported along with where the model under- or over-predicts.
5. Publish the repo with README, plots and metrics via `gh repo create`.
   - Run: `gh repo create`
   - Verify: `github-repo-url` opens the repo.
6. Persist the project using `graph_write`.
   - Run: `graph_write`
   - Verify: A `graph_query` returns the new nodes.

## Outputs

- A `graph_query` returns the new nodes.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `daily-returns` has no missing values | Check the ticker symbol and retry with a different date range. |
| Step 2 fails | The check did not hold: The fit summary shows converged estimates | Stop, read the output of `arch`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `forecast-realized-pairs` has matching dates | Reindex both series to the same dates before evaluating. |
| Step 4 fails | The check did not hold: Both metrics are reported along with where the model under- or over-predicts | Stop, read the output of `RMSE`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: `github-repo-url` opens the repo | Stop, read the output of `gh repo create`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: A `graph_query` returns the new nodes | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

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
