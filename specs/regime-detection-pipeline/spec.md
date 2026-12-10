# US-REGIME-DETECTION-PIPELINE — Fit HMM classifiers and adapt strategy parameters

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/regime-detection-pipeline/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_regime_detection_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Collect data and fit HMM regime classifier (Priority: P1)

A quant analyst needs to collect pricing indicators, extract structural features, fit Hidden Markov Model classifiers, and adapt strategy parameters to detected structural shifts.

**Acceptance Scenarios**.

1. **Given** a target asset, **When** the quant-analyst loads regime-detection-pipeline, **Then** it collects tick volumes/bid-ask spreads/rolling volatilities (data-fetcher, graph_query/sx_search, continuous period without gaps), normalizes features and computes volatility/trend indicators (compute-engine, graph_analyze, no NaN values), fits HMM to classify market state (risk-assessor, assigns state to every period), modifies strategy parameters from detected state (report-generator, graph_write, records triggering state), and persists with graph_write.

### User Story 2 - Enforce per-period state assignment (Priority: P1)

The HMM must assign a state to every period — no gaps allowed.

**Acceptance Scenarios**.

1. **Given** the hmm-state-classifications, **When** the test reads the Steps, **Then** it finds the explicit "assigns a state to every period" requirement.

## Edge Cases

- Data contains gaps: skip the gap and note.
- HMM fitting fails: retry with different number of states.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-REGIME-DETECTION-PIPELINE-R001`, `US-REGIME-DETECTION-PIPELINE-R001.1` to `.5`.
- **FR-002**: The workflow enforces per-period HMM state assignment. Rows: `US-REGIME-DETECTION-PIPELINE-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-REGIME-DETECTION-PIPELINE-R003`.

## Success Criteria

- **SC-001**: The workflow collects, normalizes, fits HMM, adapts parameters, and persists. Rows: `US-REGIME-DETECTION-PIPELINE-R001.1` through `.5`.
- **SC-002**: Every period is assigned an HMM state. Rows: `US-REGIME-DETECTION-PIPELINE-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the regime-detection-pipeline workflow that fits HMM classifiers and adapts strategy parameters.

## Scope and interfaces

In scope: the regime-detection-pipeline workflow skill and its five steps across four specialist agents.

Out of scope: the individual pricing data, the HMM fitting engine, and the graph database.
