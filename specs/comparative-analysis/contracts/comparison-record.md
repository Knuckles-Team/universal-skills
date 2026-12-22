# Seam: the skill fills and reads the engine comparison record

Governing spec: [spec.md](../spec.md).
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.1
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.2
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.3
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.5
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.6
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.7
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.8
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.9
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.10
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.11
Provider: medulla MEDULLA-REPO-INGEST-R600
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R001.1
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R001.2
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R001.3
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R001.4
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R002
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R003
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R004
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R005
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R006

## Wire shape

The skill sends the ops `open`, `add`, `seal` and `review` of the engine method `ComparisonRecord` through the served door. A finding is `{finding_id, level, subject_id, capability, claim, value?, source, label}`. The matrix, the gaps and the changes are read with a graph query.

## Refusal codes

`INVALID_ARGUMENT`, `COMPARISON_SOURCE_REQUIRED`, `COMPARISON_LEVEL_PENDING`, `COMPARISON_NAME_IN_PROPOSAL`, `COMPARISON_ABSORPTION_BLOCKED` and `ACCESS_DENIED` pass through and are shown in plain words.

## Authoritative types

medulla `ComparisonOp` in `crates/medulla-decision-statistical-types/src/decision/comparison.rs`.

## Test vectors

`tests/test_comparative_analysis.py::test_the_report_is_rendered_from_the_sealed_record`.
