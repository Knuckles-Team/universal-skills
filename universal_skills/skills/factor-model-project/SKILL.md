---
name: factor-model-project
description: >-
  Build the Fama-French 3-factor portfolio project: download the free factor data
  from Kenneth French's website, regress a portfolio's returns against market,
  size, and value factors, interpret the loadings, and publish a GitHub repo.
metadata:
  version: '1.9.0'
  spec_digest: '93ddc5e90f8939d34c4c3b765200c066a4077a56f16d1bce869cbab9138b9536'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
  skill_type: workflow
  domain: finance-workflows
  agent: quant_researcher
  team_config: quantitative_trading_team
  tags: [quant, factor-model, fama-french, regression, portfolio, workflow]
---

# Factor Model Project Workflow

Project 2 of the quant portfolio. Replicate the Fama-French 3-factor model (market
beta, size, value). See `quant-career-docs/reference/strategies.md`.

<!-- spec:begin -->
## Goal

Build the Fama-French 3-factor portfolio project: download the free factor data from Kenneth French's website, regress a portfolio's returns against market, size, and value factors, interpret the loadings, and publish a GitHub repo.

## Steps

1. Fetch the factor data with `data-science-mcp` from Kenneth French's library.
   - Run: `data-science-mcp`
   - Verify: Verify that `factor-returns` has Mkt-RF, SMB, HML and RF columns with an aligned date index.
2. Pull asset returns via yfinance with `data-science-mcp`.
   - Run: `data-science-mcp`
   - Verify: Verify that `excess-returns` equals returns minus RF and covers the same dates.
3. Regress excess returns on the factors with OLS in statsmodels.
   - Run: `factor-loadings`
   - Verify: Verify that `factor-loadings` includes coefficients, t-stats and R-squared.
4. Interpret the loadings.
   - Run: `factor-interpretation`
   - Verify: Verify that `factor-interpretation` states the market, size and value tilt and what the model does not explain.
5. Publish the repository to GitHub with a README and a `what didn't work` section.
   - Run: `what didn't work`
   - Verify: Verify that `github-repo-url` loads.
6. Persist the project with `graph_write`.
   - Run: `graph_write`
   - Verify: Verify that `graph_query` returns the project node linked to the portfolio.

## Outputs

- Verify that `graph_query` returns the project node linked to the portfolio.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that `factor-returns` has Mkt-RF, SMB, HML and RF columns with an aligned date index | Resample the returns to monthly frequency before regression. |
| Step 2 fails | The check did not hold: Verify that `excess-returns` equals returns minus RF and covers the same dates | Stop, read the output of `data-science-mcp`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify that `factor-loadings` includes coefficients, t-stats and R-squared | Resample the returns to monthly frequency before regression. |
| Step 4 fails | The check did not hold: Verify that `factor-interpretation` states the market, size and value tilt and what the model does not explain | Stop, read the output of `factor-interpretation`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that `github-repo-url` loads | Run `gh auth status` and choose an unused repo name before pushing again. |
| Step 6 fails | The check did not hold: Verify that `graph_query` returns the project node linked to the portfolio | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: fetch-french-factors
**Agent**: `quant_researcher`
**Tools**: `data-science-mcp`

Download the Fama-French 3-factor data (Mkt-RF, SMB, HML, RF) from Kenneth
French's website. Align the date index.
Expected: `factor-returns`

### Step 2: fetch-returns
**Agent**: `quant_developer`
**Tools**: `data-science-mcp`

Pull returns for a portfolio or asset under study via yfinance; compute excess
returns over the risk-free rate.
Expected: `excess-returns`

### Step 3: regress-factors [depends_on: Step 1, Step 2]
**Agent**: `quant_researcher`

Regress excess returns on the three factors (OLS via statsmodels). Capture
coefficients, t-stats, and R-squared.
Expected: `factor-loadings`

### Step 4: interpret-loadings [depends_on: Step 3]
**Agent**: `quant_researcher`

Interpret the loadings (market/size/value tilt) and alpha. State what the model
does and does not explain — honest analysis.
Expected: `factor-interpretation`

### Step 5: github-publish [depends_on: Step 4]
**Agent**: `quant_developer`

Publish a GitHub repo with README, regression results, clean code, and an honest
"what didn't work" section.
Expected: `github-repo-url`

### Step 6: kg-persist [depends_on: Step 5]
**Agent**: `quant_researcher`
**Tools**: `graph_write`

Persist the project and factor loadings as typed nodes linked to the portfolio.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Date indices do not align | Monthly factors against daily returns | Resample the returns to monthly frequency before regression. |
| Regression has very low R-squared | Wrong asset or window | Check the asset ticker and sample window, and report the result honestly. |
| Push to GitHub fails | Missing credentials or repo name clash | Run `gh auth status` and choose an unused repo name before pushing again. |

## Output
- A reproduced Fama-French 3-factor regression with interpreted loadings
- A published GitHub portfolio repo

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — fetch-french-factors; Step 2 — fetch-returns
- **After level 0:** Step 3 — regress-factors
- **After level 1:** Step 4 — interpret-loadings
- **After level 2:** Step 5 — github-publish
- **After level 3:** Step 6 — kg-persist

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
