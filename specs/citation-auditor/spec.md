# US-CITATION-AUDITOR — Audit citations for reachability, authority, attribution, and claim support

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/citation-auditor/`
Part: skills.library — Skill library
Depends-on: WebFetch, grep, file system tools.
Code: `tests/test_citation_auditor.py`

## User Scanners & Testing

### User Story 1 - Evaluate claim-to-source support for citations (Priority: P1)

A researcher needs to audit whether each citation is reachable, authoritative enough, correctly attributed, and actually supports the nearby claim — including qualifiers and freshness. This skill does not invent replacement evidence or rewrite the document.

**Acceptance Scanners**.

1. **Given** a sourced draft, ** When** the researcher loads citation-auditor, ** Then** it enumerates factual claims and attached citations, retrieves cited sources when accessible (marks inaccessible material as unverified, does not guess from title/snippet), compares full claim (scope, population, date, quantity, causality, qualifiers) with what the source supports, prefers primary/authoritative/current sources when required, and does not penalize a source merely for disagreeing with the draft.

## Edge Cases

- Source inaccessible: mark as unverified, do not guess.
- Source disagrees with draft: do not penalize.
- Citation incorrectly attributed: flag and continue.

## Requirements

- **FR-001**: The workflow invokes four audit phases: enumerate, retrieve, compare, report. Rows: `US-CITATION-AUDITOR-R001`, `US-CITATION-AUDITOR-R001.1` to `.4`.
- **FR-002**: The workflow enforces inaccessible sources marked as unverified. Rows: `US-CITATION-AUDITOR-R002`.
- **FR-003**: The workflow does not invent replacement evidence. Rows: `US-CITATION-AUDITOR-R003`.

## Success Criteria

- **SC-001**: The workflow enumerates claims, retrieves sources, compares, and reports. Rows: `US-CITATION-AUDITOR-R001.1` through `.4`.
- **SC-002**: Inaccessible sources are marked as unverified. Rows: `US-CITATION-AUDITOR-R002`.

## Assumptions

- WebFetch and file system tools are accessible.

## Why a new spec

No spec owns the citation-auditor skill that audits citations for reachability, authority, and claim support.

## Scope and interfaces

In scope: the citation-auditor skill and its four audit phases.

Out of scope: the individual citations, the sources, and the document content.
