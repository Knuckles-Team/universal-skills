# US-MARKET-DATA-INGESTION — Ingest, validate, and profile quantitative market data

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/market-data-ingestion/`
Part: skills.library — Skill library
Depends-on: quant-data-ingest, data-quality-auditor, dataset-profiler (atomic skills).
Code: `tests/test_market_data_ingestion.py`

## User Scenarios & Testing

### User Story 1 - Ingest and validate quantitative market data (Priority: P1)

A researcher needs to ingest quantitative market data for a supplied universe, validate it against a declared rule set, and profile its structure. The workflow does not backtest or place trades.

**Acceptance Scenarios**.

1. **Given** an asset universe, date range, and data-quality rule set, **When** the workflow runs, **Then** it invokes quant-data-ingest (returns normalized_market_dataset), data-quality-auditor (returns quality_report), and dataset-profiler (returns dataset_profile), and returns the normalized dataset.

### User Story 2 - Enforce quality audit before profiling (Priority: P1)

The quality audit must run before profiling, and empty profiles must be rejected.

**Acceptance Scenarios**.

1. **Given** a normalized dataset, **When** the workflow runs Steps 1-2, **Then** Step 2 (quality audit) completes before Step 3 (profiling).

## Edge Cases

- Ingest returns nothing: re-check universe/date range, correct symbols, re-invoke.
- Quality report flags rule violations: inspect failing rows, narrow date range or drop symbols, re-ingest.
- Profile is empty: pass normalized_market_dataset from Step 0 to dataset-profiler.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-MARKET-DATA-INGESTION-R001`, `US-MARKET-DATA-INGESTION-R001.1` to `.3`.
- **FR-002**: The workflow enforces sequential quality audit before profiling. Rows: `US-MARKET-DATA-INGESTION-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-MARKET-DATA-INGESTION-R003`.

## Success Criteria

- **SC-001**: The workflow produces normalized data, quality report, and dataset profile. Rows: `US-MARKET-DATA-INGESTION-R001.1` through `.3`.
- **SC-002**: Quality audit completes before profiling. Rows: `US-MARKET-DATA-INGESTION-R002`.

## Assumptions

- quant-data-ingest, data-quality-auditor, and dataset-profiler atomic skills are available.
- Timeseries Memory backend is accessible.

## Why a new spec

No spec owns the market-data-ingestion workflow that ingests, validates, and profiles quantitative market data.

## Scope and interfaces

In scope: the market-data-ingestion workflow skill and its three steps.

Out of scope: the individual data sources, the quality rule set, and the Timeseries Memory implementation.
