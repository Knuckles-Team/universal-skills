# US-TRADE-JOURNAL-ANALYSIS — Paper-trade and profile the execution log

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/trade-journal-analysis/`
Part: skills.library — Skill library
Depends-on: freqtrade-executor, dataset-profiler (atomic skills).
Code: `tests/test_trade_journal_analysis.py`

## User Scenarios & Testing

### User Story 1 - Paper-trade and profile execution log (Priority: P1)

A researcher needs to execute a supplied strategy via paper trading with freqtrade to produce a trade execution log, then profile the log's structure and statistics. The workflow only paper-trades and never places live orders.

**Acceptance Scenarios**.

1. **Given** a strategy definition, asset universe, and execution window, **When** the workflow runs, **Then** it invokes freqtrade-executor (returns trade_execution_log with executed trades), and dataset-profiler (returns trade_journal_profile with structure and statistics), and returns the profile.

### User Story 2 - Enforce dry-run mode (Priority: P1)

The workflow must confirm that freqtrade ran in dry-run mode.

**Acceptance Scenarios**.

1. **Given** the execution log, **When** the test reads the Steps, **Then** it finds the explicit "only paper-trades" and "never places live orders" requirements.

## Edge Cases

- Paper trading returns empty log: check strategy definition and retry.
- Profiler fails: check log format and retry.

## Requirements

- **FR-001**: The workflow invokes two steps. Rows: `US-TRADE-JOURNAL-ANALYSIS-R001`, `US-TRADE-JOURNAL-ANALYSIS-R001.1` to `.2`.
- **FR-002**: The workflow enforces dry-run mode (no live orders). Rows: `US-TRADE-JOURNAL-ANALYSIS-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-TRADE-JOURNAL-ANALYSIS-R003`.

## Success Criteria

- **SC-001**: The workflow produces an execution log and profile. Rows: `US-TRADE-JOURNAL-ANALYSIS-R001.1` through `.2`.
- **SC-002**: No live orders are placed. Rows: `US-TRADE-JOURNAL-ANALYSIS-R002`.

## Assumptions

- freqtrade-executor and dataset-profiler atomic skills are available.
- Timeseries Memory and freqtrade are accessible.

## Why a new spec

No spec owns the trade-journal-analysis workflow that paper-trades and profiles execution logs.

## Scope and interfaces

In scope: the trade-journal-analysis workflow skill and its two steps.

Out of scope: the individual strategy, the freqtrade engine, and the data profiler.
