---
name: ml-classification-project
description: >-
  Build the ML-classification portfolio project: engineer technical-indicator
  features, train an XGBoost model to predict whether the S and P 500 will be up or
  down tomorrow, benchmark it against a coin flip, and publish a GitHub repo.
metadata:
  version: '1.9.0'
  spec_digest: '548af8197410db5fc2271600bdc05e20c3f7f5c5958a063ad944761a506b2cff'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
  skill_type: workflow
  domain: finance-workflows
  agent: quant_researcher
  team_config: quantitative_trading_team
  tags: [quant, machine-learning, xgboost, classification, portfolio, workflow]
---

# ML Classification Project Workflow

Project 5 of the quant portfolio. Predict next-day direction (not price) and
benchmark honestly against a coin flip. See
`quant-career-docs/reference/ml-for-finance.md`.

<!-- spec:begin -->
## Goal

Build the ML-classification portfolio project: engineer technical-indicator features, train an XGBoost model to predict whether the S and P 500 will be up or down tomorrow, benchmark it against a coin flip, and publish a GitHub repo.

## Steps

1. Engineer features with `data-science-mcp` from yfinance S&P 500 history.
   - Run: `data-science-mcp`
   - Verify: `feature-matrix` has no rows using future data, for example by checking the shifted target column.
2. Train the classifier with `xgboost.XGBClassifier` or LightGBM on a time-ordered split.
   - Run: `xgboost.XGBClassifier`
   - Verify: The split dates show train strictly before test.
3. Benchmark out-of-sample accuracy and AUC against a coin flip and a majority baseline.
   - Run: `benchmark-comparison`
   - Verify: `benchmark-comparison` lists all three numbers.
4. Evaluate Sharpe, max drawdown and CAGR vs benchmark.
   - Run: `evaluation-metrics`
   - Verify: `evaluation-metrics` states whether the edge survives costs.
5. Publish the repo with `gh repo create`.
   - Run: `gh repo create`
   - Verify: `github-repo-url` loads and its README has a what-didn't-work section.
6. Persist the project with `graph_write`.
   - Run: `graph_write`
   - Verify: A `graph_query` returns the project node linked to the portfolio.

## Outputs

- A `graph_query` returns the project node linked to the portfolio.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `feature-matrix` has no rows using future data, for example by checking the shifted target column | Stop, read the output of `data-science-mcp`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The split dates show train strictly before test | Stop, read the output of `xgboost.XGBClassifier`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `benchmark-comparison` lists all three numbers | Stop, read the output of `benchmark-comparison`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `evaluation-metrics` states whether the edge survives costs | Stop, read the output of `evaluation-metrics`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: `github-repo-url` loads and its README has a what-didn't-work section | Stop, read the output of `gh repo create`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: A `graph_query` returns the project node linked to the portfolio | Stop, read the output of `graph_write`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: engineer-features
**Agent**: `quant_researcher`
**Tools**: `data-science-mcp`

Pull S and P 500 history via yfinance and engineer technical-indicator features
(returns, moving averages, RSI, volatility, momentum). Ensure features use only
past data — no lookahead.
Expected: `feature-matrix`

### Step 2: train-xgboost [depends_on: Step 1]
**Agent**: `quant_researcher`

Train an XGBoost/LightGBM classifier to predict up/down for the next day. Use
time-aware train/test splitting (no shuffling across time).
Expected: `trained-classifier`

### Step 3: benchmark-coinflip [depends_on: Step 2]
**Agent**: `quant_researcher`

Evaluate out-of-sample accuracy/AUC and benchmark against a 50/50 coin flip and a
naive majority-class baseline.
Expected: `benchmark-comparison`

### Step 4: evaluate [depends_on: Step 3]
**Agent**: `risk_analyst`

If the classifier drives a strategy, report Sharpe, max drawdown, CAGR vs
benchmark. State whether the edge survives costs — honest analysis.
Expected: `evaluation-metrics`

### Step 5: github-publish [depends_on: Step 4]
**Agent**: `quant_developer`

Publish a GitHub repo with README, metrics, the coin-flip benchmark, clean code,
and an honest "what didn't work" section.
Expected: `github-repo-url`

### Step 6: kg-persist [depends_on: Step 5]
**Agent**: `quant_researcher`
**Tools**: `graph_write`

Persist the project and metrics as typed nodes linked to the portfolio.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| AUC near 0.5 | No real edge | Report it honestly in the README and avoid tuning on the test set |
| Suspiciously high accuracy | Lookahead leakage in features | Shift features by one day and retrain |
| yfinance returns empty | Ticker or network issue | Use a different ticker set or cached CSV |

## Output
- An XGBoost direction classifier benchmarked against a coin flip
- A published GitHub portfolio repo

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — engineer-features
- **After level 0:** Step 2 — train-xgboost
- **After level 1:** Step 3 — benchmark-coinflip
- **After level 2:** Step 4 — evaluate
- **After level 3:** Step 5 — github-publish
- **After level 4:** Step 6 — kg-persist

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
