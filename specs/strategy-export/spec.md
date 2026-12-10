# US-STRATEGY-EXPORT — Validate, export, deploy, and publish a strategy

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/strategy-export/`
Part: skills.library — Skill library
Depends-on: data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools).
Code: `tests/test_strategy_export.py`

## User Scenarios & Testing

### User Story 1 - Export strategy from validated list to community registry (Priority: P1)

A quant analyst needs to select a validated strategy, export it (e.g. to pinescript), deploy to freqtrade in dry-run mode, publish to the community registry, and persist results.

**Acceptance Scenarios**.

1. **Given** a validated strategy id, **When** the quant-analyst loads strategy-export, **Then** it selects the strategy (emerald_strategy_list, id appears in returned list), exports it (emerald_strategy_export, format=pinescript, returns non-empty source), deploys to freqtrade dry-run mode (dry_run enabled, logs show dry-run no live orders), publishes to community registry (meristem strategy_sharing.py, returns published entry for strategy id), and persists with graph_write.

### User Story 2 - Enforce dry-run deployment (Priority: P1)

The workflow must deploy to freqtrade in dry-run mode with no live orders.

**Acceptance Scenarios**.

1. **Given** the deployment logs, **When** the test reads the Steps, **Then** it finds the explicit "dry-run mode" and "no live orders" requirements.

## Edge Cases

- Strategy not in list: retry with different strategy id.
- Export returns empty: check strategy format and retry.
- Registry publish fails: retry with different registry parameters.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-STRATEGY-EXPORT-R001`, `US-STRATEGY-EXPORT-R001.1` to `.5`.
- **FR-002**: The workflow enforces dry-run deployment. Rows: `US-STRATEGY-EXPORT-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-STRATEGY-EXPORT-R003`.

## Success Criteria

- **SC-001**: The workflow selects, exports, deploys, publishes, and persists. Rows: `US-STRATEGY-EXPORT-R001.1` through `.5`.
- **SC-002**: Deployment is in dry-run mode only. Rows: `US-STRATEGY-EXPORT-R002`.

## Assumptions

- The quant-analyst agent is available.
- emerald_strategy_* tools, freqtrade, meristem, graph_write are accessible.

## Why a new spec

No spec owns the strategy-export workflow that exports validated strategies and deploys to community registries.

## Scope and interfaces

In scope: the strategy-export workflow skill and its five steps across four specialist agents.

Out of scope: the individual strategies, the freqtrade engine, the community registry, and the graph database.
