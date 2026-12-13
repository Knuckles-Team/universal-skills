---
name: sentiment-alpha-project
description: >-
  Build the sentiment-alpha portfolio project: scrape financial news headlines
  (NewsAPI free tier), score them with FinBERT, construct a sentiment signal,
  backtest it leak-free, and publish a GitHub repo.
metadata:
  version: '1.9.0'
  spec_digest: '96ae40a42b9e95f913de6ddccc082feb3a5ad9bc698245b917fcf029e0598c56'
  version: '1.9.0'
  author: Knuckles-Team
  concept: 'CONCEPT:KG-2.6'
  skill_type: workflow
  domain: finance-workflows
  agent: quant_researcher
  team_config: quantitative_trading_team
  tags: [quant, sentiment, finbert, nlp, alpha, portfolio, workflow]
---

# Sentiment Alpha Project Workflow

Project 4 of the quant portfolio. Turn news sentiment into a tradable signal. See
`quant-career-docs/reference/ml-for-finance.md`.

<!-- spec:begin -->
## Goal

Build the sentiment-alpha portfolio project: scrape financial news headlines (NewsAPI free tier), score them with FinBERT, construct a sentiment signal, backtest it leak-free, and publish a GitHub repo.

## Steps

1. Pull headlines for the target tickers from the NewsAPI free tier using the `data-science-mcp` tools.
   - Run: `data-science-mcp`
   - Verify: `timestamped-headlines` carries a publication timestamp on every item to avoid lookahead.
2. Run FinBERT over the headlines to get per-headline sentiment.
   - Run: `sentiment-scores`
   - Verify: `sentiment-scores` has a positive, negative or neutral label for every headline.
3. Aggregate the scores into a daily per-ticker signal and define the long, flat or short mapping.
   - Run: `sentiment-signal`
   - Verify: `sentiment-signal` has one value per ticker per day.
4. Backtest the signal with fees and slippage and audit for lookahead bias.
   - Run: `backtest-metrics`
   - Verify: `backtest-metrics` reports Sharpe, max drawdown and CAGR versus benchmark.
5. Publish the GitHub repo with README, metrics, clean code and a "what didn't work" section.
   - Run: `github-repo-url`
   - Verify: `github-repo-url` resolves and the README contains the metrics.
6. Persist the project and metrics as typed nodes using `graph_write`.
   - Run: `graph_write`
   - Verify: A `graph_query` returns the project linked to the portfolio.

## Outputs

- A `graph_query` returns the project linked to the portfolio.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `timestamped-headlines` carries a publication timestamp on every item to avoid lookahead | Narrow the tickers or date range and collect over several days. |
| Step 2 fails | The check did not hold: `sentiment-scores` has a positive, negative or neutral label for every headline | Stop, read the output of `sentiment-scores`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `sentiment-signal` has one value per ticker per day | Stop, read the output of `sentiment-signal`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `backtest-metrics` reports Sharpe, max drawdown and CAGR versus benchmark | Re-align signals to headline timestamps, shift by one bar, and re-run. |
| Step 5 fails | The check did not hold: `github-repo-url` resolves and the README contains the metrics | Add the "what didn't work" section and the full metrics before publishing. |
| Step 6 fails | The check did not hold: A `graph_query` returns the project linked to the portfolio | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |
<!-- spec:end -->

### Step 1: scrape-news
**Agent**: `quant_developer`
**Tools**: `data-science-mcp`

Pull financial news headlines for target tickers from the NewsAPI free tier.
Timestamp each headline for point-in-time alignment (avoid lookahead).
Expected: `timestamped-headlines`

### Step 2: finbert-score [depends_on: Step 1]
**Agent**: `quant_researcher`

Run FinBERT over the headlines to produce per-headline sentiment scores
(positive/negative/neutral).
Expected: `sentiment-scores`

### Step 3: build-signal [depends_on: Step 2]
**Agent**: `quant_researcher`

Aggregate sentiment into a daily per-ticker signal; define the mapping from
sentiment to position (long/flat/short).
Expected: `sentiment-signal`

### Step 4: backtest [depends_on: Step 3]
**Agent**: `quant_developer`

Backtest the sentiment signal with realistic fees/slippage; audit for lookahead
bias. Report Sharpe, max drawdown, CAGR vs benchmark.
Expected: `backtest-metrics`

### Step 5: github-publish [depends_on: Step 4]
**Agent**: `quant_developer`

Publish a GitHub repo with README, metrics, clean code, and an honest "what didn't
work" section.
Expected: `github-repo-url`

### Step 6: kg-persist [depends_on: Step 5]
**Agent**: `quant_researcher`
**Tools**: `graph_write`

Persist the project and metrics as typed nodes linked to the portfolio.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| NewsAPI returns too few headlines | The free tier limits date range and volume | Narrow the tickers or date range and collect over several days. |
| Backtest looks implausibly strong | Lookahead bias from untimestamped headlines | Re-align signals to headline timestamps, shift by one bar, and re-run. |
| Published repo lacks credibility | The README omits honest limitations | Add the "what didn't work" section and the full metrics before publishing. |
| `graph_write` persistence is rejected | A node has no type or no link target | Re-issue `graph_write` with a typed node and an edge to an entity located first with `graph_query`. |

## Output
- A FinBERT-driven sentiment-alpha signal, backtested honestly
- A published GitHub portfolio repo

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 1 — scrape-news
- **After level 0:** Step 2 — finbert-score
- **After level 1:** Step 3 — build-signal
- **After level 2:** Step 4 — backtest
- **After level 3:** Step 5 — github-publish
- **After level 4:** Step 6 — kg-persist

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
