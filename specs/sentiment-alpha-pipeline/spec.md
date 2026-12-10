# US-SENTIMENT-ALPHA-PIPELINE — Crawl news/social sentiment and backtest alpha signal

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/sentiment-alpha-pipeline/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_sentiment_alpha_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Scrape news, evaluate sentiment, and backtest fused signal (Priority: P1)

A quant analyst needs to crawl web news, evaluate social posts for sentiment spikes, fuse sentiment signals, and backtest correlation results.

**Acceptance Scenarios**.

1. **Given** a ticker universe, **When** the quant-analyst loads sentiment-alpha-pipeline, **Then** it scrapes news/blogs/academic articles (data-fetcher, graph_query/sx_search, has timestamps), monitors social platforms for ticker sentiment spikes (compute-engine, graph_analyze, counts per ticker and time bucket), fuses news and social signals into one sentiment score (risk-assessor, covers each ticker present in both inputs), backtests the fused signal (report-generator, graph_write/document_tools, reports Sharpe and drawdown), and persists with graph_write.

### User Story 2 - Enforce fused signal coverage (Priority: P1)

The fused sentiment score must cover each ticker present in both news and social inputs.

**Acceptance Scenarios**.

1. **Given** the fused signals, **When** the test reads the Steps, **Then** it finds the explicit "covers each ticker present in both inputs" requirement.

## Edge Cases

- No news found for a ticker: skip the ticker and note.
- Social mentions contain NaN: clean data and retry.
- Backtest fails: check signal quality and retry.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-SENTIMENT-ALPHA-PIPELINE-R001`, `US-SENTIMENT-ALPHA-PIPELINE-R001.1` to `.5`.
- **FR-002**: The workflow enforces fused signal coverage for all input tickers. Rows: `US-SENTIMENT-ALPHA-PIPELINE-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SENTIMENT-ALPHA-PIPELINE-R003`.

## Success Criteria

- **SC-001**: The workflow scrapes, monitors, fuses, backtests, and persists. Rows: `US-SENTIMENT-ALPHA-PIPELINE-R001.1` through `.5`.
- **SC-002**: Fused sentiment covers all input tickers. Rows: `US-SENTIMENT-ALPHA-PIPELINE-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the sentiment-alpha-pipeline workflow that crawls news/social sentiment and backtests alpha signals.

## Scope and interfaces

In scope: the sentiment-alpha-pipeline workflow skill and its five steps across four specialist agents.

Out of scope: the individual news sources, social platforms, the sentiment analysis engine, and the graph database.
