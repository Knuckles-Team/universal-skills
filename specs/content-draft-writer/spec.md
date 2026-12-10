# US-CONTENT-DRAFT-WRITER — Write a complete first draft from an approved outline with claim-to-source traceability

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CONTENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/content-draft-writer/`
Part: skills.library — Skill library
Depends-on: approved outline, source packet, voice guide.
Code: `tests/test_content_draft_writer.py`

## User Scanners & Testing

### User Story 1 - Write one draft following the approved outline (Priority: P1)

A content writer needs to write a complete first draft from an approved outline, source packet, audience, and voice constraints while preserving claim-to-source traceability. Requires approved outline, audience, format, target length, voice guide, source packet, and citation style.

**Acceptance Scanners**.

1. **Given** an approved outline and source packet, ** When** the writer loads content-draft-writer, ** Then** it requires all inputs (approved outline, audience, format, target length, voice guide, source packet, citation style — states missing constraints before drafting), writes one draft following the outline (preserves outline's thesis and section intent, does not silently expand scope, does not turn unresolved outline items into confident assertions), and preserves claim-to-source traceability throughout.

## Edge Cases

- Missing input: ask user for the missing constraint before drafting.
- Contradiction in outline: flag and ask user before proceeding.
- Source packet incomplete: note missing sources and continue.

## Requirements

- **FR-001**: The workflow enforces all required inputs before drafting. Rows: `US-CONTENT-DRAFT-WRITER-R001`, `US-CONTENT-DRAFT-WRITER-R001.1` to `.1`.
- **FR-002**: The workflow enforces the draft follows the approved outline. Rows: `US-CONTENT-DRAFT-WRITER-R002`.
- **FR-003**: The workflow enforces claim-to-source traceability. Rows: `US-CONTENT-DRAFT-WRITER-R003`.

## Success Criteria

- **SC-001**: The workflow requires inputs and writes the draft. Rows: `US-CONTENT-DRAFT-WRITER-R001.1` through `.1`.
- **SC-002**: All required inputs are required before drafting. Rows: `US-CONTENT-DRAFT-WRITER-R001`.

## Assumptions

- The approved outline and source packet are available.

## Why a new spec

No spec owns the content-draft-writer skill that writes drafts from approved outlines with claim-to-source traceability.

## Scope and interfaces

In scope: the content-draft-writer skill and its input requirements + drafting contract.

Out of scope: the individual drafts, the source packets, and the approved outlines.
