# US-FACTOR-HYPOTHESIS-EXTRACTOR — Convert audited finance papers into testable factor hypotheses

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/factor-hypothesis-extractor/`
Part: skills.library — Skill library
Depends-on: citation-audited paper/evidence packet, signal-auditor.
Code: `tests/test_factor_hypothesis_extractor.py`

## User Scanners & Testing

### User Story 1 - Translate audited claims into explicit, testable factor hypotheses (Priority: P1)

A quant researcher needs to convert an audited quantitative-finance paper or evidence packet into explicit, testable factor hypotheses without sourcing data or running a backtest: signal definition, timing assumptions, test parameters, falsification criteria.

**Acceptance Scanners**.

1. **Given** an audited paper or evidence packet, ** When** the researcher loads factor-hypothesis-extractor, ** Then** it extracts for each distinct hypothesis (hypothesis ID, source claim IDs, signal inputs/transformations/formula/pseudocode, direction, expected relationship, economic rationale as stated by source, population/period/lag/construction/limitations preserved from source), and marks unresolved definitions explicitly instead of choosing convenient conventions.

## Edge Cases

- Source omits necessary definition: mark as unresolved, do not guess.
- Evidence packet missing: ask user for the audited paper.
- Multiple hypotheses in source: extract each separately.

## Requirements

- **FR-001**: The workflow extracts all required hypothesis fields. Rows: `US-FACTOR-HYPOTHESIS-EXTRACTOR-R001`, `US-FACTOR-HYPOTHESIS-EXTRACTOR-R001.1` to `.1`.
- **FR-002**: The workflow preserves the source's population, period, lag, construction, and limitations. Rows: `US-FACTOR-HYPOTHESIS-EXTRACTOR-R002`.
- **FR-003**: The workflow does not convert associations into causal or investable claims. Rows: `US-FACTOR-HYPOTHESIS-EXTRACTOR-R003`.

## Success Criteria

- **SC-001**: The workflow extracts complete hypothesis definitions. Rows: `US-FACTOR-HYPOTHESIS-EXTRACTOR-R001.1` through `.1`.
- **SC-002**: Source's population/period/lag/construction/limitations are preserved. Rows: `US-FACTOR-HYPOTHESIS-EXTRACTOR-R002`.

## Assumptions

- The audited paper or evidence packet is available.

## Why a new spec

No spec owns the factor-hypothesis-extractor skill that converts audited finance papers into testable factor hypotheses.

## Scope and interfaces

In scope: the factor-hypothesis-extractor skill and its hypothesis extraction steps.

Out of scope: the individual papers, the evidence packets, and the hypothesis definitions.
