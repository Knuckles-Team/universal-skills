# US-CROSS-ASSET-CORRELATION — Collect multi-ticker price data and construct correlation matrices

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/cross-asset-correlation/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_cross_asset_correlation.py`

## User Scenarios & Testing

### User Story 1 - Collect price data and construct rolling correlation matrices (Priority: P1)

A quant analyst needs to collect multi-ticker price data for equities, commodities, and currencies, construct rolling correlation matrices, flag eigenvalue anomalies, and adjust portfolio scale limits.

**Acceptance Scenarios**.

1. **Given** a set of assets, **When** the quant-analyst loads cross-asset-correlation, **Then** it collects price feeds (data-fetcher, graph_query/sx_search), fits rolling correlation matrices and eigenvalues (compute-engine, graph_analyze), detects eigenvalue breakdowns (risk-assessor), updates portfolio limit scales (report-generator, graph_write), and persists with graph_write.

### User Story 2 - Enforce eigenvalue anomaly detection (Priority: P1)

The workflow must detect eigenvalue breakdowns in sector correlations and adjust portfolio limits accordingly.

**Acceptance Scenarios**.

1. **Given** a correlation matrix, **When** the workflow reaches Step 3, **Then** it detects eigenvalue breakdowns and generates signals for each flagged sector.

## Edge Cases

- Price data missing for a ticker: skip the ticker and note.
- No eigenvalue breakdown: report zero signals.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-CROSS-ASSET-CORRELATION-R001`, `US-CROSS-ASSET-CORRELATION-R001.1` to `.5`.
- **FR-002**: The workflow enforces eigenvalue anomaly detection. Rows: `US-CROSS-ASSET-CORRELATION-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-CROSS-ASSET-CORRELATION-R003`.

## Success Criteria

- **SC-001**: The workflow collects prices, fits matrices, detects anomalies, and adjusts limits. Rows: `US-CROSS-ASSET-CORRELATION-R001.1` through `.5`.
- **SC-002**: Eigenvalue breakdowns are flagged per sector. Rows: `US-CROSS-ASSET-CORRELATION-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the cross-asset-correlation workflow that collects price data and constructs rolling correlation matrices.

## Scope and interfaces

In scope: the cross-asset-correlation workflow skill and its five steps across four specialist agents.

Out of scope: the price data sources, the graph database, and the portfolio limit system.
