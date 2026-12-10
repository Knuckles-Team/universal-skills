# US-DATA-DICTIONARY-BUILDER — Create a data dictionary from schema, owner notes, and governance

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DATA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/data-dictionary-builder/`
Part: skills.library — Skill library
Depends-on: dataset profile, schema, domain notes, data classification.
Code: `tests/test_data_dictionary_builder.py`

## User Scanners & Testing

### User Story 1 - Document schema and owner-confirmed field meanings (Priority: P1)

A data engineer needs to convert a dataset profile, declared schema, and domain-owner notes into a concise data dictionary with field meanings, types, units, null semantics, sensitivity, provenance, and caveats. Does not infer business meaning from column names alone or alter the dataset.

**Acceptance Scanners**.

1. **Given** a dataset identifier and schema, ** When** the engineer loads data-dictionary-builder, ** Then** it documents the dataset (dataset identifier, version/fingerprint, owner, source, refresh cadence, structural profile with types and nullability, domain notes with business meaning/calculations/units/codes/limitations, data-classification and retention requirements), separates observed facts from interpretations requiring confirmation, and outputs a concise data dictionary.

## Edge Cases

- Schema incomplete: mark fields as unconfirmed.
- Owner notes missing: mark domain notes as pending.
- Data classification missing: note as unknown.

## Requirements

- **FR-001**: The workflow enforces separation of observed facts from interpretations. Rows: `US-DATA-DICTIONARY-BUILDER-R001`, `US-DICTIONARY-BUILDER-R001.1` to `.1`.
- **FR-002**: The workflow enforces all data dictionary fields (meanings, types, units, null semantics, sensitivity, provenance, caveats). Rows: `US-DATA-DICTIONARY-BUILDER-R002`.
- **FR-003**: The workflow does not infer business meaning from column names alone. Rows: `US-DATA-DICTIONARY-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow documents the dataset and outputs the dictionary. Rows: `US-DATA-DICTIONARY-BUILDER-R001.1` through `.1`.
- **SC-002**: Observed facts are separated from interpretations. Rows: `US-DATA-DICTIONARY-BUILDER-R001`.

## Assumptions

- The dataset profile, schema, and domain notes are available.

## Why a new spec

No spec owns the data-dictionary-builder skill that creates data dictionaries from schema and owner notes.

## Scope and interfaces

In scope: the data-dictionary-builder skill and its documentation steps.

Out of scope: the individual datasets, the schemas, and the data dictionaries.
