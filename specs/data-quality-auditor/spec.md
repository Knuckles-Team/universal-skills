# US-DATA-QUALITY-AUDITOR — Validate data against a JSON rule set and emit pass/fail report

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DATA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/data-quality-auditor/`
Part: skills.library — Skill library
Depends-on: validate_dataset.py script, quality-rules.json.
Code: `tests/test_data_quality_auditor.py`

## User Scanners & Testing

### User Story 1 - Validate CSV/TSV/JSON/JSONL against explicit JSON rules (Priority: P1)

A data engineer needs to validate CSV, TSV, JSON, or JSON Lines data against an explicit JSON rule set and emit a redacted, machine-readable pass/fail report. Checks required columns, nullability, uniqueness, types, ranges, allowed values, and row-count expectations. Does not repair data or infer unstated business rules.

**Acceptance Scanners**.

1. **Given** a dataset and a quality-rules.json file, ** When** the engineer loads data-quality-auditor, ** Then** it runs validate_dataset.py (python scripts/validate_dataset.py data.csv --rules quality-rules.json), checks all rule keys (required_columns, non_null, unique, types, ranges, allowed_values, row_count), emits a redacted report (counts and row numbers but never raw failing values), and exits nonzero on violations (--warn-only for non-blocking audit).

## Edge Cases

- Rule file missing: ask user for a quality-rules.json.
- Dataset not found: check path and retry.
- Violation found: report and continue.

## Requirements

- **FR-001**: The workflow supports seven rule keys. Rows: `US-DATA-QUALITY-AUDITOR-R001`, `US-DATA-QUALITY-AUDITOR-R001.1` to `.7`.
- **FR-002**: The workflow enforces redacted report (no raw failing values). Rows: `US-DATA-QUALITY-AUDITOR-R002`.
- **FR-003**: The workflow exits nonzero on violations. Rows: `US-DATA-QUALITY-AUDITOR-R003`.

## Success Criteria

- **SC-001**: The workflow validates all seven rule keys. Rows: `US-DATA-QUALITY-AUDITOR-R001.1` through `.7`.
- **SC-002**: Redacted report enforces no raw failing values. Rows: `US-DATA-QUALITY-AUDITOR-R002`.

## Assumptions

- validate_dataset.py script is available.

## Why a new spec

No spec owns the data-quality-auditor skill that validates data against a JSON rule set.

## Scope and interfaces

In scope: the data-quality-auditor skill and its seven rule keys.

Out of scope: the individual datasets, the quality-rules.json file, and the validate_dataset.py script.
