# US-PARAMETER-SWEEP-OPTIMIZER — Parallel parameter sweep optimization

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/parameter-sweep-optimizer/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_parameter_sweep_optimizer.py`

## User Scenarios & Testing

### User Story 1 - Spawn 25 parallel parameter sweep configurations (Priority: P1)

A quant analyst needs to spawn 25 parallel parameter sweep configurations, extract performance curves, plot response surfaces, and designate optimal parameter configurations.

**Acceptance Scenarios**.

1. **Given** a strategy to optimize, **When** the quant-analyst loads parameter-sweep-optimizer, **Then** it spawns 25 configurations (data-fetcher, graph_query/sx_search), extracts metrics (compute-engine, graph_analyze), plots the response surface (risk-assessor, graph_analyze), selects optimal parameters (report-generator, graph_write), and persists with graph_write.

### User Story 2 - Enforce stable basin detection (Priority: P1)

The workflow must identify stable basins in the response surface.

**Acceptance Scenarios**.

1. **Given** the response surface, **When** the test reads the Steps, **Then** it finds the explicit requirement for `volatility-response-surface-plot` to show stable basins.

## Edge Cases

- Some parameter configs fail: skip and note.
- No stable basin found: widen parameter ranges and retry.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-PARAMETER-SWEEP-OPTIMIZER-R001`, `US-PARAMETER-SWEEP-OPTIMIZER-R001.1` to `.5`.
- **FR-002**: The workflow enforces stable basin detection in the response surface. Rows: `US-PARAMETER-SWEEP-OPTIMIZER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-PARAMETER-SWEEP-OPTIMIZER-R003`.

## Success Criteria

- **SC-001**: The workflow spawns 25 configs, extracts metrics, and plots surfaces. Rows: `US-PARAMETER-SWEEP-OPTIMIZER-R001.1` through `.5`.
- **SC-002**: Stable basins are identified in the response surface. Rows: `US-PARAMETER-SWEEP-OPTIMIZER-R002`.

## Assumptions

- The quant-analyst agent is available.
- graph_query, sx_search, graph_analyze, graph_write are accessible.

## Why a new spec

No spec owns the parameter-sweep-optimizer workflow that spawns parallel parameter sweep configurations.

## Scope and interfaces

In scope: the parameter-sweep-optimizer workflow skill and its five steps across four specialist agents.

Out of scope: the individual strategy configurations, the response surface fitting engine, and the graph database.
