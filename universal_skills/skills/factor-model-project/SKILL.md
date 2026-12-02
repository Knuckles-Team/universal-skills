---
name: factor-model-project
skill_type: workflow
description: >-
  Build the Fama-French 3-factor portfolio project: download the free factor data
  from Kenneth French's website, regress a portfolio's returns against market,
  size, and value factors, interpret the loadings, and publish a GitHub repo.
domain: finance-workflows
agent: quant_researcher
team_config: quantitative_trading_team
tags: [quant, factor-model, fama-french, regression, portfolio, workflow]
metadata:
  spec_digest: '3b82a61e9ed9c72f9ed4798f9c7e19f8e058e240bfefcd34f99f6712df0503b1'
  version: '1.7.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
---

# Factor Model Project Workflow

Project 2 of the quant portfolio. Replicate the Fama-French 3-factor model (market
beta, size, value). See `quant-career-docs/reference/strategies.md`.

## Steps

1. Fetch the factor data with `data-science-mcp` from Kenneth French's library. Verify that `factor-returns` has Mkt-RF, SMB, HML and RF columns with an aligned date index.
2. Pull asset returns via yfinance with `data-science-mcp`. Verify that `excess-returns` equals returns minus RF and covers the same dates.
3. Regress excess returns on the factors with OLS in statsmodels. Verify that `factor-loadings` includes coefficients, t-stats and R-squared.
4. Interpret the loadings. Verify that `factor-interpretation` states the market, size and value tilt and what the model does not explain.
5. Publish the repository to GitHub with a README and a `what didn't work` section. Verify that `github-repo-url` loads.
6. Persist the project with `graph_write`. Verify that `graph_query` returns the project node linked to the portfolio.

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

<!-- spec:begin -->
## Goal

Fama-French 3-factor portfolio project

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
