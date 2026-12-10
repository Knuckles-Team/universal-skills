# US-CONTENT-OUTLINE-BUILDER — Create a structured, evidence-aware content outline

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CONTENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/content-outline-builder/`
Part: skills.library — Skill library
Depends-on: content brief, source packet, voice guide.
Code: `tests/test_content_outline_builder.py`

## User Scanners & Testing

### User Story 1 - Turn a content brief and source packet into a structured outline (Priority: P1)

A content writer needs to turn an approved content brief and source packet into a structured, evidence-aware outline with a thesis, section purposes, claim placement, and source mapping.

**Acceptance Scanners**.

1. **Given** a content brief and source packet, ** When** the writer loads content-outline-builder, ** Then** it requires all required inputs (audience, objective, channel/format, target length, voice, call to action, source packet with stable identifiers, mandatory points, prohibited claims, publication constraints — marks missing inputs as open questions, does not invent research), creates one outline (preserves uncertainty, leaves unsupported claims visibly unresolved), and maps claims to sources.

## Edge Cases

- Missing input: mark as open question, do not invent research.
- Prohibited claim found: flag and remove.
- Unsupported claim: leave visibly unresolved.

## Requirements

- **FR-001**: The workflow enforces all required inputs before creating the outline. Rows: `US-CONTENT-OUTLINE-BUILDER-R001`, `US-CONTENT-OUTLINE-BUILDER-R001.1` to `.1`.
- **FR-002**: The workflow enforces evidence-aware claims with source mapping. Rows: `US-CONTENT-OUTLINE-BUILDER-R002`.
- **FR-003**: The workflow leaves unsupported claims visibly unresolved. Rows: `US-CONTENT-OUTLINE-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow requires inputs and creates the outline. Rows: `US-CONTENT-OUTLINE-BUILDER-R001.1` through `.1`.
- **SC-002**: All required inputs are required before creating the outline. Rows: `US-CONTENT-OUTLINE-BUILDER-R001`.

## Assumptions

- The content brief and source packet are available.

## Why a new spec

No spec owns the content-outline-builder skill that creates structured, evidence-aware content outlines.

## Scope and interfaces

In scope: the content-outline-builder skill and its input requirements + outline creation.

Out of scope: the individual outlines, the source packets, and the content briefs.
