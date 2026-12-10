# US-SLIPPAGE-ANALYSIS — Paper-trade strategy and capture slippage report

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/slippage-analysis/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, freqtrade-executor (atomic skills).
Code: `tests/test_slippage_analysis.py`

## User Scenarios & Testing

### User Story 1 - Capture slippage report from paper trading (Priority: P1)

A researcher needs to ingest reference market data and execute a supplied strategy via paper trading with freqtrade to capture its fill/slippage report. The workflow only paper-trades and never places live orders.

**Acceptance Scenarios**.

1. **Given** a strategy definition, asset universe, and execution window, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns non-empty normalized_market_dataset), freqtrade-executor in dry-run mode (returns execution_report with fills/price/slippage fields), and confirms no live orders were placed (dry_run=true in config).

### User Story 2 - Enforce dry-run mode (Priority: P1)

The workflow must confirm that freqtrade ran in dry-run mode with no live orders.

**Acceptance Scenarios**.

1. **Given** the execution report, **When** the test reads the Steps, **Then** it finds the explicit "dry_run=true" and "no live orders" requirements.

## Edge Cases

- Ingest returns empty: check universe for valid symbols.
- Freqtrade dry-run fails: fix strategy definition, re-invoke.
- Config has dry_run=false: set to true and re-invoke.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-SLIPPAGE-ANALYSIS-R001`, `US-SLIPPAGE-ANALYSIS-R001.1` to `.3`.
- **FR-002**: The workflow enforces dry-run mode (no live orders). Rows: `US-SLIPPAGE-ANALYSIS-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-SLIPPAGE-ANALYSIS-R003`.

## Success Criteria

- **SC-001**: The workflow captures a slippage report from paper trading. Rows: `US-SLIPPAGE-ANALYSIS-R001.1` through `.3`.
- **SC-002**: No live orders are placed. Rows: `US-SLIPPAGE-ANALYSIS-R002`.

## Assumptions

- quant-data-ingest and freqtrade-executor atomic skills are available.
- Timeseries Memory and freqtrade are accessible.

## Why a new spec

No spec owns the slippage-analysis workflow that captures slippage reports from paper trading.

## Scope and interfaces

In scope: the slippage-analysis workflow skill and its three steps.

Out of scope: the individual strategy, the freqtrade engine, and the data sources.
