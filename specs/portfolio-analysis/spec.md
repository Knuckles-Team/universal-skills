# US-PORTFOLIO-ANALYSIS — Extract holdings and compute risk metrics

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/portfolio-analysis/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor (specialist agents with tools).
Code: `tests/test_portfolio_analysis.py`

## User Scenarios & Testing

### User Story 1 - Extract holdings and compute risk metrics (Priority: P1)

A quant analyst needs to extract the latest holdings and benchmark data, compute risk metrics (risk metrics, exposures, VaR), synthesize into a markdown report, and persist the results.

**Acceptance Scenarios**.

1. **Given** a portfolio, **When** the quant-analyst loads portfolio-analysis, **Then** it extracts holdings and benchmark data (data-fetcher, graph_query/sx_search, non-empty with retrieval date), computes risk metrics/exposures/VaR (compute-engine, graph_analyze, each metric has window), synthesizes into a markdown report (risk-assessor, graph_query/graph_analyze, lists every holding and metric), and persists with graph_write.

### User Story 2 - Enforce per-metric window reporting (Priority: P1)

Every risk metric must report its calculation window.

**Acceptance Scenarios**.

1. **Given** the computed metrics, **When** the test reads the Steps, **Then** it finds the explicit requirement that "each metric is calculated from the extracted holdings and reports its window."

## Edge Cases

- No holdings found: report and exit.
- Risk metric computation fails: retry with different parameters.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across three specialist agents. Rows: `US-PORTFOLIO-ANALYSIS-R001`, `US-PORTFOLIO-ANALYSIS-R001.1` to `.4`.
- **FR-002**: The workflow enforces per-metric window reporting. Rows: `US-PORTFOLIO-ANALYSIS-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-PORTFOLIO-ANALYSIS-R003`.

## Success Criteria

- **SC-001**: The workflow extracts holdings, computes metrics, synthesizes, and persists. Rows: `US-PORTFOLIO-ANALYSIS-R001.1` through `.4`.
- **SC-002**: Every metric reports its window. Rows: `US-PORTFOLIO-ANALYSIS-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the portfolio-analysis workflow that extracts holdings and computes risk metrics.

## Scope and interfaces

In scope: the portfolio-analysis workflow skill and its four steps across three specialist agents.

Out of scope: the individual portfolio holdings, the risk metric computations, and the graph database.
