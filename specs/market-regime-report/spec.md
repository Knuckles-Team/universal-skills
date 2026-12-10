# US-MARKET-REGIME-REPORT — Backtest regime-classification factors and render report

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/market-regime-report/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, qlib-backtester, document-converter (atomic skills).
Code: `tests/test_market_regime_report.py`

## User Scenarios & Testing

### User Story 1 - Ingest data, backtest regime factors, render report (Priority: P1)

A researcher needs to ingest market data, backtest a supplied regime-classification factor set with Qlib, and render the results as a formatted report. The workflow does not place trades or guarantee regime persistence.

**Acceptance Scenarios**.

1. **Given** a regime-classification factor set, asset universe, and date range, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset), qlib-backtester (returns regime_backtest_report), and document-converter (returns regime_report_document in Markdown/PDF), and returns the formatted report.

### User Story 2 - Enforce no trading (Priority: P1)

The workflow does not place trades or guarantee regime persistence.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "does not place trades" and "does not guarantee regime persistence" statements.

## Edge Cases

- Ingest returns nothing: re-check universe/date range, correct symbols, re-invoke.
- Backtest fails: compare factor names against dataset columns, fix factor definition, re-invoke.
- Report renders blank: confirm backtest output is non-empty, request Markdown output.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-MARKET-REGIME-REPORT-R001`, `US-MARKET-REGIME-REPORT-R001.1` to `.3`.
- **FR-002**: The workflow enforces no trading. Rows: `US-MARKET-REGIME-REPORT-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-MARKET-REGIME-REPORT-R003`.

## Success Criteria

- **SC-001**: The workflow produces a formatted regime report. Rows: `US-MARKET-REGIME-REPORT-R001.1` through `.3`.
- **SC-002**: No trades are placed. Rows: `US-MARKET-REGIME-REPORT-R002`.

## Assumptions

- quant-data-ingest, qlib-backtester, and document-converter atomic skills are available.
- Timeseries Memory and Qlib backtesting engine are accessible.

## Why a new spec

No spec owns the market-regime-report workflow that backtests regime factors and renders reports.

## Scope and interfaces

In scope: the market-regime-report workflow skill and its three steps.

Out of scope: the Qlib engine, the individual regime factors, and the document converter.
