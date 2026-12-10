# US-PNL-ATTRIBUTION — Backtest multi-factor strategy and render attribution report

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/pnl-attribution/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, qlib-backtester, document-converter (atomic skills).
Code: `tests/test_pnl_attribution.py`

## User Scenarios & Testing

### User Story 1 - Ingest data, backtest, and render PnL attribution (Priority: P1)

A researcher needs to ingest market data, backtest a supplied multi-factor strategy with Qlib, and render the per-factor performance breakdown as a formatted attribution document. The workflow does not place trades.

**Acceptance Scenarios**.

1. **Given** a multi-factor strategy definition, asset universe, and date range, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset), qlib-backtester (returns backtest_report with per-factor performance), and document-converter (returns attribution_document), and returns the formatted attribution report.

### User Story 2 - Enforce no trading (Priority: P1)

The workflow does not place trades.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads it, **Then** it finds the explicit "does not place trades" statement.

## Edge Cases

- Ingest returns nothing: re-check universe/date range, correct symbols, re-invoke.
- Backtest fails: compare factor names against dataset columns, fix factor definition, re-invoke.
- Report renders blank: confirm backtest output is non-empty.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-PNL-ATTRIBUTION-R001`, `US-PNL-ATTRIBUTION-R001.1` to `.3`.
- **FR-002**: The workflow enforces no trading. Rows: `US-PNL-ATTRIBUTION-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-PNL-ATTRIBUTION-R003`.

## Success Criteria

- **SC-001**: The workflow produces a formatted PnL attribution report. Rows: `US-PNL-ATTRIBUTION-R001.1` through `.3`.
- **SC-002**: No trades are placed. Rows: `US-PNL-ATTRIBUTION-R002`.

## Assumptions

- quant-data-ingest, qlib-backtester, and document-converter atomic skills are available.
- Timeseries Memory and Qlib backtesting engine are accessible.

## Why a new spec

No spec owns the pnl-attribution workflow that backtests multi-factor strategies and renders attribution reports.

## Scope and interfaces

In scope: the pnl-attribution workflow skill and its three steps.

Out of scope: the Qlib engine, the individual factors, and the document converter.
