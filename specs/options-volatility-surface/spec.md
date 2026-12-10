# US-OPTIONS-VOLATILITY-SURFACE — Fetch options chains and fit volatility surface

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/options-volatility-surface/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_options_volatility_surface.py`

## User Scenarios & Testing

### User Story 1 - Fetch options chains and fit volatility surface (Priority: P1)

A quant analyst needs to fetch multi-expiry options chain price metrics, fit implied volatility surface curves, and identify skew arbitrage opportunities.

**Acceptance Scenarios**.

1. **Given** an options symbol, **When** the quant-analyst loads options-volatility-surface, **Then** it collects chains (data-fetcher, graph_query/sx_search), fits the IV surface (compute-engine, graph_analyze), detects anomalies (risk-assessor), proposes trades (report-generator, proposals only), and persists with graph_write.

### User Story 2 - Enforce proposals-only execution (Priority: P1)

The workflow must only propose trades — it never executes them.

**Acceptance Scenarios**.

1. **Given** the arbitrage orders, **When** the test reads the Steps, **Then** it finds the explicit "proposals only" statement in the expected output for Step 4.

## Edge Cases

- Options chain data unavailable: retry with different expiry.
- No anomalies detected: report zero anomalies.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-OPTIONS-VOLATILITY-SURFACE-R001`, `US-OPTIONS-VOLATILITY-SURFACE-R001.1` to `.5`.
- **FR-002**: The workflow enforces proposals-only execution. Rows: `US-OPTIONS-VOLATILITY-SURFACE-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-OPTIONS-VOLATILITY-SURFACE-R003`.

## Success Criteria

- **SC-001**: The workflow collects chains, fits surface, detects anomalies, and proposes. Rows: `US-OPTIONS-VOLATILITY-SURFACE-R001.1` through `.5`.
- **SC-002**: Only proposals are generated, no execution. Rows: `US-OPTIONS-VOLATILITY-SURFACE-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the options-volatility-surface workflow that fetches options chains and fits volatility surfaces.

## Scope and interfaces

In scope: the options-volatility-surface workflow skill and its five steps across four specialist agents.

Out of scope: the options data sources, the volatility surface fitting engine, and the graph database.
