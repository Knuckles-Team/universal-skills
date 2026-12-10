# US-PORTFOLIO-STRESS-TEST — Run historical crash scenarios and rate shock exposures

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/portfolio-stress-test/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_portfolio_stress_test.py`

## User Scenarios & Testing

### User Story 1 - Run historical crash scenarios and rate shock exposures (Priority: P1)

A quant analyst needs to aggregate return curves, run historical crash scenarios, compute rate shock exposures, and compile a risk audit scorecard.

**Acceptance Scenarios**.

1. **Given** a portfolio, **When** the quant-analyst loads portfolio-stress-test, **Then** it gathers historical holdings and benchmark returns (data-fetcher, graph_query/sx_search, covers each crisis window), simulates returns for historical crises (compute-engine, graph_analyze, one result per scenario), applies treasury yield shocks to current pricing (risk-assessor, states shock size), aggregates drawdowns into a compliance scorecard (report-generator, graph_write/document_tools, includes both crash and rate-shock results), and persists with graph_write.

### User Story 2 - Enforce dual-scenario coverage (Priority: P1)

The workflow must cover both historical crash scenarios AND treasury yield rate shocks.

**Acceptance Scenarios**.

1. **Given** the stress scorecard, **When** the test reads the Steps, **Then** it finds the explicit requirement that the scorecard includes both crash and rate-shock results.

## Edge Cases

- Historical data unavailable for a crisis window: skip and note.
- Rate shock computation fails: retry with different shock size.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-PORTFOLIO-STRESS-TEST-R001`, `US-PORTFOLIO-STRESS-TEST-R001.1` to `.5`.
- **FR-002**: The workflow enforces dual-scenario coverage (crash + rate shock). Rows: `US-PORTFOLIO-STRESS-TEST-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-PORTFOLIO-STRESS-TEST-R003`.

## Success Criteria

- **SC-001**: The workflow gathers, simulates, shocks, aggregates, and persists. Rows: `US-PORTFOLIO-STRESS-TEST-R001.1` through `.5`.
- **SC-002**: Both crash and rate-shock scenarios are covered. Rows: `US-PORTFOLIO-STRESS-TEST-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the portfolio-stress-test workflow that runs historical crash scenarios and rate shock exposures.

## Scope and interfaces

In scope: the portfolio-stress-test workflow skill and its five steps across four specialist agents.

Out of scope: the historical crisis data, the treasury yield data, and the graph database.
