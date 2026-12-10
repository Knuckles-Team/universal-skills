# US-DATASET-READINESS-ASSESSMENT — Profile, validate, and produce a data dictionary

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DATA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/dataset-readiness-assessment/`
Part: skills.library — Skill library
Depends-on: profiling-specialist, quality-specialist, documentation-specialist (specialist agents).
Code: `tests/test_dataset_readiness_assessment.py`

## User Scanners & Testing

### User Story 1 - Profile a dataset, validate against quality rules, produce a data dictionary (Priority: P1)

A workflow orchestrator needs to profile a CSV/TSV/JSON/JSONL dataset, validate it against reviewed quality rules, and produce an owner-confirmed data dictionary for analysis, ingestion, governance review, or handoff.

**Acceptance Scanners**.

1. **Given** a local dataset, ** When** the orchestrator loads dataset-readiness-assessment, ** Then** it profiles the dataset (profiling-specialist with dataset-profiler, structural and statistical profile), validates against reviewed quality rules (quality-specialist with data-quality-auditor, pass/fail report), and produces an owner-confirmed data dictionary (documentation-specialist with data-dictionary-builder, dictionary with field meanings/types/units/null semantics/sensitivity/provenance/caveats).

## User Scanners & Testing

### Requirements

- Parallel specialist agent execution.
- Owner confirmation on the data dictionary.
- Pass/fail report from quality audit.

### Edge Cases

- Profiling fails: retry with different parameters.
- Quality audit fails: check rules and retry.
- Dictionary production fails: retry with different schema.

## Requirements

- **FR-001**: The workflow invokes three specialist steps in parallel mode. Rows: `US-DATASET-READINESS-ASSESSMENT-R001`, `US-DATASET-READINESS-ASSESSMENT-R001.1` to `.3`.
- **FR-002**: The workflow enforces parallel specialist agent execution. Rows: `US-DATASET-READINESS-ASSESSMENT-R002`.
- **FR-003**: The workflow enforces owner confirmation on the data dictionary. Rows: `US-DATASET-READINESS-ASSESSMENT-R003`.

## Success Criteria

- **SC-001**: The workflow profiles, validates, and produces a dictionary. Rows: `US-DATASET-READINESS-ASSESSMENT-R001.1` through `.3`.
- **SC-002**: Parallel specialist agent execution is enforced. Rows: `US-DATASET-READINESS-ASSESSMENT-R002`.

## Assumptions

- The workflow-orchestrator agent is available.
- dataset-profiler, data-quality-auditor, and data-dictionary-builder are accessible.

## Why a new spec

No spec owns the dataset-readiness-assessment skill that profiles, validates, and produces data dictionaries.

## Scope and interfaces

In scope: the dataset-readiness-assessment skill and its three specialist steps.

Out of scope: the individual datasets, the specialist agents, and the data dictionaries.
