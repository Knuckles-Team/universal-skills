# US-SENTIMENT-ALPHA-PROJECT — Build sentiment alpha portfolio project with FinBERT

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/sentiment-alpha-project/`
Part: skills.library — Skill library
Depends-on: data-science-mcp, FinBERT, Backtrader/Zipline, gh CLI, graph_write.
Code: `tests/test_sentiment_alpha_project.py`

## User Scenarios & Testing

### User Story 1 - Build sentiment alpha project from news to tradable signal (Priority: P1)

A quant researcher needs to scrape financial news headlines from NewsAPI free tier, score them with FinBERT, construct a sentiment signal, backtest leak-free, and publish a GitHub repo.

**Acceptance Scenarios**.

1. **Given** target tickers, **When** the quant-researcher loads sentiment-alpha-project, **Then** it pulls headlines (data-science-mcp, NewsAPI free tier, timestamped to avoid lookahead), runs FinBERT scoring (per-headline positive/negative/neutral), aggregates into daily per-ticker signal (long/flat/short mapping), backtests with fees/slippage (audits for lookahead bias, reports Sharpe/max drawdown/CAGR vs benchmark), publishes the repo (gh repo create, README with metrics/what-didn't-work), and persists to KG (graph_write, graph_query returns project linked to portfolio).

### User Story 2 - Enforce timestamp alignment (Priority: P1)

The workflow must ensure headlines are timestamped for point-in-time alignment to avoid lookahead.

**Acceptance Scenarios**.

1. **Given** the headlines, **When** the test reads the Steps, **Then** it finds the explicit "timestamped to avoid lookahead" requirement.

## Edge Cases

- NewsAPI returns empty: retry with different tickers or date range.
- FinBERT fails: check headline text encoding and retry.
- Backtest fails: check data alignment and retry.

## Requirements

- **FR-001**: The workflow invokes six steps. Rows: `US-SENTIMENT-ALPHA-PROJECT-R001`, `US-SENTIMENT-ALPHA-PROJECT-R001.1` to `.6`.
- **FR-002**: The workflow enforces timestamp alignment for point-in-time correctness. Rows: `US-SENTIMENT-ALPHA-PROJECT-R002`.
- **FR-003**: The workflow publishes the repo and persists to KG. Rows: `US-SENTIMENT-ALPHA-PROJECT-R003`.

## Success Criteria

- **SC-001**: The workflow scrapes, scores, aggregates, backtests, and publishes. Rows: `US-SENTIMENT-ALPHA-PROJECT-R001.1` through `.6`.
- **SC-002**: All headlines are timestamped for point-in-time alignment. Rows: `US-SENTIMENT-ALPHA-PROJECT-R002`.

## Assumptions

- data-science-mcp, FinBERT, Backtrader/Zipline, gh CLI, and graph_write are available.
- NewsAPI free tier access is available.

## Why a new spec

No spec owns the sentiment-alpha-project workflow that builds a sentiment alpha portfolio project.

## Scope and interfaces

In scope: the sentiment-alpha-project workflow skill and its six steps.

Out of scope: the NewsAPI, the FinBERT model, the backtesting engine, and the graph database.
