# US-PORTFOLIO-TEARSHEET-GEN — Backtest existing portfolio and render tearsheet

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/portfolio-tearsheet-gen/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, qlib-backtester, document-converter (atomic skills).
Code: `tests/test_portfolio_tearsheet_gen.py`

## User Scenarios & Testing

### User Story 1 - Backtest existing portfolio and render tearsheet (Priority: P1)

A researcher needs to ingest market data for an already-held multi-position portfolio's holdings, backtest the portfolio with Qlib, and render the resulting performance metrics as a formatted tearsheet document. The workflow never places or recommends live trades.

**Acceptance Scenarios**.

1. **Given** portfolio holdings (positions and weights), date range, and benchmark, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset covering every holding for the range), qlib-backtester (returns backtest_report), and document-converter (returns formatted tearsheet_document), and returns the tearsheet.

### User Story 2 - Enforce no trading (Priority: P1)

The workflow never places or recommends live trades.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "never places or recommends live trades" statement.

## Edge Cases

- Ingest returns empty: check holdings for valid symbols.
- Backtest fails: fix factor/strategy definition, re-invoke.
- Document renders blank: confirm backtest output is non-empty.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-PORTFOLIO-TEARSHEET-GEN-R001`, `US-PORTFOLIO-TEARSHEET-GEN-R001.1` to `.3`.
- **FR-002**: The workflow enforces no trading. Rows: `US-PORTFOLIO-TEARSHEET-GEN-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-PORTFOLIO-TEARSHEET-GEN-R003`.

## Success Criteria

- **SC-001**: The workflow backtests the portfolio and produces a formatted tearsheet. Rows: `US-PORTFOLIO-TEARSHEET-GEN-R001.1` through `.3`.
- **SC-002**: No trades are placed or recommended. Rows: `US-PORTFOLIO-TEARSHEET-GEN-R002`.

## Assumptions

- quant-data-ingest, qlib-backtester, and document-converter atomic skills are available.
- Timeseries Memory and Qlib backtesting engine are accessible.

## Why a new spec

No spec owns the portfolio-tearsheet-gen workflow that backtests existing portfolios and renders tearsheets.

## Scope and interfaces

In scope: the portfolio-tearsheet-gen workflow skill and its three steps.

Out of scope: the individual portfolio holdings, the Qlib engine, and the document converter.
