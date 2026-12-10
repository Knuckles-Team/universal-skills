# US-DATASET-PROFILER — Produce read-only structural and statistical profile of data

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DATA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/dataset-profiler/`
Part: skills.library — Skill library
Depends-on: profile_dataset.py script, CSV/TSV/JSON/JSONL support.
Code: `tests/test_dataset_profiler.py`

## User Scanners & Testing

### User Story 1 - Profile local data without changing it or exposing example values (Priority: P1)

A data engineer needs to produce a read-only structural and statistical profile of CSV, TSV, JSON, or JSON Lines data: SHA-256 fingerprint, row count, observed columns, nulls, type distribution, bounded distinct count, numeric range/mean, string-length range. Supports --limit 50000 and --output profile.json.

**Acceptance Scanners**.

1. **Given** a local dataset, ** When** the engineer loads dataset-profiler, ** Then** it profiles the data (python scripts/profile_dataset.py path/to/data.csv or data.jsonl --limit 50000 --output profile.json), reports SHA-256 fingerprint, row count, observed columns, nulls, type distribution, bounded distinct count, numeric range/mean, string-length range, does not change the dataset, and does not expose example values.

## Edge Cases

- File not found: check path and retry.
- Large dataset: use --limit to cap.
- Output write fails: check directory and retry.

## Requirements

- **FR-001**: The workflow enforces read-only: no data change or example value exposure. Rows: `US-DATASET-PROFILER-R001`, `US-DATASET-PROFILER-R001.1` to `.1`.
- **FR-002**: The workflow enforces all profiling metrics (SHA-256, row count, columns, nulls, type distribution, distinct count, numeric range/mean, string-length range). Rows: `US-DATASET-PROFILER-R002`.
- **FR-003**: The workflow supports CSV, TSV, JSON, JSONL, and NDJSON. Rows: `US-DATASET-PROFILER-R003`.

## Success Criteria

- **SC-001**: The workflow profiles the dataset and reports all metrics. Rows: `US-DATASET-PROFILER-R001.1` through `.1`.
- **SC-002**: Read-only enforcement: no data change or example value exposure. Rows: `US-DATASET-PROFILER-R001`.

## Assumptions

- profile_dataset.py script is available.

## Why a new spec

No spec owns the dataset-profiler skill that produces read-only structural and statistical profiles of data.

## Scope and interfaces

In scope: the dataset-profiler skill and its profiling metrics.

Out of scope: the individual datasets, the profile_dataset.py script, and the profile output.
