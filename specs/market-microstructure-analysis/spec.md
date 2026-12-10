# US-MARKET-MICROSTRUCTURE-ANALYSIS — Audit order book snapshots and compute VPIN metrics

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/market-microstructure-analysis/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_market_microstructure_analysis.py`

## User Scenarios & Testing

### User Story 1 - Audit order book snapshots and compute VPIN metrics (Priority: P1)

A quant analyst needs to audit millisecond order book snapshot logs, compute VPIN metrics, decompose bid-ask spreads, and compile execution cost optimization recommendations.

**Acceptance Scenarios**.

1. **Given** order book data for a symbol, **When** the quant-analyst loads market-microstructure-analysis, **Then** it collects order book snapshots (data-fetcher), computes VPIN and order flow imbalance (compute-engine, graph_analyze), decomposes bid-ask spread (risk-assessor), compiles the impact report (report-generator, graph_write/document_tools), and persists with graph_write.

### User Story 2 - Enforce spread decomposition (Priority: P1)

The workflow must decompose the bid-ask spread into inventory and adverse-selection components.

**Acceptance Scenarios**.

1. **Given** the order book data, **When** the workflow reaches Step 3, **Then** it decomposes the spread and reports both inventory and adverse-selection components.

## Edge Cases

- No order book snapshots: report and exit.
- Spread decomposition fails: retry with different parameters.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-MARKET-MICROSTRUCTURE-ANALYSIS-R001`, `US-MARKET-MICROSTRUCTURE-ANALYSIS-R001.1` to `.5`.
- **FR-002**: The workflow enforces bid-ask spread decomposition. Rows: `US-MARKET-MICROSTRUCTURE-ANALYSIS-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-MARKET-MICROSTRUCTURE-ANALYSIS-R003`.

## Success Criteria

- **SC-001**: The workflow collects snapshots, computes VPIN, decomposes spread, and reports. Rows: `US-MARKET-MICROSTRUCTURE-ANALYSIS-R001.1` through `.5`.
- **SC-002**: Spread is decomposed into inventory and adverse-selection components. Rows: `US-MARKET-MICROSTRUCTURE-ANALYSIS-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the market-microstructure-analysis workflow that audits order book snapshots and computes VPIN metrics.

## Scope and interfaces

In scope: the market-microstructure-analysis workflow skill and its five steps across four specialist agents.

Out of scope: the order book data sources, the VPIN computation, and the graph database.
