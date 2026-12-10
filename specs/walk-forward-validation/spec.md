# US-WALK-FORWARD-VALIDATION — Generate walk-forward windows and test stability

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/walk-forward-validation/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_walk_forward_validation.py`

## User Scenarios & Testing

### User Story 1 - Generate 5 overlapping windows and test out-of-sample stability (Priority: P1)

A quant analyst needs to divide historical feeds into overlapping walk-forward segments, run parallel window fits, test out-of-sample stability, and aggregate validation statistics.

**Acceptance Scenarios**.

1. **Given** historical data, **When** the quant-analyst loads walk-forward-validation, **Then** it generates 5 overlapping train/test windows (data-fetcher, graph_query/sx_search, non-overlapping test periods), trains a model per window (compute-engine, graph_analyze, one entry per window), backtests each fit on its test segment (risk-assessor, one result per window), aggregates out-of-sample returns (report-generator, graph_write/document_tools, stability across windows), and persists with graph_write.

### User Story 2 - Enforce non-overlapping test periods (Priority: P1)

The workflow must ensure each walk-forward window has non-overlapping test periods.

**Acceptance Scenarios**.

1. **Given** the segmented windows, **When** the test reads the Steps, **Then** it finds the explicit "non-overlapping test periods" requirement.

## Edge Cases

- Some window fits fail: note the failure and exclude from aggregation.
- Instability detected: widen the training window and retry.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-WALK-FORWARD-VALIDATION-R001`, `US-WALK-FORWARD-VALIDATION-R001.1` to `.5`.
- **FR-002**: The workflow enforces non-overlapping test periods. Rows: `US-WALK-FORWARD-VALIDATION-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-WALK-FORWARD-VALIDATION-R003`.

## Success Criteria

- **SC-001**: The workflow generates windows, trains, backtests, aggregates, and persists. Rows: `US-WALK-FORWARD-VALIDATION-R001.1` through `.5`.
- **SC-002**: All test periods are non-overlapping. Rows: `US-WALK-FORWARD-VALIDATION-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the walk-forward-validation workflow that generates walk-forward windows and tests stability.

## Scope and interfaces

In scope: the walk-forward-validation workflow skill and its five steps across four specialist agents.

Out of scope: the individual data feeds, the model fitting engine, and the graph database.
