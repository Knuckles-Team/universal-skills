# US-PUBLICATION-PREFLIGHT — Read-only final readiness check on a publication artifact

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CONTENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/publication-preflight/`
Part: skills.library — Skill library
Depends-on: artifact file, channel-specific rules.
Code: `tests/test_publication_preflight.py`

## User Scanners & Testing

### User Story 1 - Read-only final readiness check with pass/warning/block decision (Priority: P1)

A content editor needs to perform a read-only final readiness check on a publication artifact and return a pass, warning, or block decision with evidence. Checks completeness, links, citations, metadata, accessibility, rights, and approvals. Does not publish or silently repair the artifact.

**Acceptance Scanners**.

1. **Given** a publication artifact and channel, ** When** the editor loads publication-preflight, ** Then** it inspects the final artifact without mutating it (checks required sections/assets/metadata/dates/owners/calls to action, links resolve to intended destinations, citations are syntactically complete, images/audio/video/tables/interactive elements have accessible alternatives, rights/licenses/releases/attribution/privacy/confidential-information reviews are recorded, channel-specific rendering/length/dimensions/encoding/file-format constraints are met), and returns a pass/warning/block decision with evidence.

## Edge Cases

- Missing asset: report as warning or block.
- Link broken: report and continue checking others.
- Accessibility gap: flag for remediation.

## Requirements

- **FR-001**: The workflow enforces read-only: no mutation or publication. Rows: `US-PUBLICATION-PREFLIGHT-R001`, `US-PUBLICATION-PREFLIGHT-R001.1` to `.1`.
- **FR-002**: The workflow returns pass/warning/block with evidence. Rows: `US-PUBLICATION-PREFLIGHT-R002`.
- **FR-003**: The workflow checks channel-specific constraints. Rows: `US-PUBLICATION-PREFLIGHT-R003`.

## Success Criteria

- **SC-001**: The workflow inspects the artifact and returns pass/warning/block. Rows: `US-PUBLICATION-PREFLIGHT-R001.1` through `.1`.
- **SC-002**: Read-only enforcement: no mutation or publication. Rows: `US-PUBLICATION-PREFLIGHT-R001`.

## Assumptions

- The artifact file and channel-specific rules are available.

## Why a new spec

No spec owns the publication-preflight skill that performs read-only final readiness checks.

## Scope and interfaces

In scope: the publication-preflight skill and its read-only inspection + decision.

Out of scope: the individual artifacts, the channels, and the preflight rules.
