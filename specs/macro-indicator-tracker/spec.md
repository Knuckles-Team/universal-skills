# US-MACRO-INDICATOR-TRACKER — Locate and ingest macroeconomic indicator releases

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/macro-indicator-tracker/`
Part: skills.library — Skill library
Depends-on: web-search, quant-data-ingest (atomic skills).
Code: `tests/test_macro_indicator_tracker.py`

## User Scenarios & Testing

### User Story 1 - Locate and ingest macro indicator releases (Priority: P1)

A researcher needs to locate publicly reported macroeconomic indicator releases (CPI, GDP, rates, and similar) and ingest them into the Timeseries Memory backend. The workflow does not interpret or forecast regime shifts.

**Acceptance Scenarios**.

1. **Given** an indicator list and lookback window, **When** the workflow runs, **Then** it invokes web-search with the indicator list and lookback to locate releases, normalizes releases via quant-data-ingest to store normalized_macro_series in Timeseries Memory with one series per indicator, and returns the normalized series.

### User Story 2 - Enforce no interpretation or forecasting (Priority: P1)

The workflow must not interpret or forecast regime shifts. It only locates and ingests structured data.

**Acceptance Scenarios**.

1. **Given** a request to forecast a regime shift, **When** the workflow detects this, **Then** it declines, since the workflow does not interpret or forecast.

## Edge Cases

- Indicator not found: use the official name and geography in web-search.
- Series misaligned: normalize frequency in the ingest step.
- Request to forecast: decline.

## Requirements

- **FR-001**: The workflow invokes two steps. Rows: `US-MACRO-INDICATOR-TRACKER-R001`, `US-MACRO-INDICATOR-TRACKER-R001.1` to `.2`.
- **FR-002**: The workflow enforces no interpretation or forecasting. Rows: `US-MACRO-INDICATOR-TRACKER-R002`.
- **FR-003**: The workflow stores one series per indicator in Timeseries Memory. Rows: `US-MACRO-INDICATOR-TRACKER-R003`.

## Success Criteria

- **SC-001**: The workflow locates and ingests all requested indicators. Rows: `US-MACRO-INDICATOR-TRACKER-R001.1` through `.2`.
- **SC-002**: No forecasting or interpretation occurs. Rows: `US-MACRO-INDICATOR-TRACKER-R002`.

## Assumptions

- web-search and quant-data-ingest atomic skills are available.
- Timeseries Memory backend is accessible.

## Why a new spec

No spec owns the macro-indicator-tracker workflow that locates and ingests macroeconomic indicator releases.

## Scope and interfaces

In scope: the macro-indicator-tracker workflow skill and its two steps.

Out of scope: the individual macro indicators, the web search engine, and the Timeseries Memory implementation.
