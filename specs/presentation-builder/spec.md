# US-PRESENTATION-BUILDER — Outline, draft, and render Marp presentation slides

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/presentation-builder/`
Part: skills.library — Skill library
Depends-on: content-outline-builder, content-draft-writer, marp-presentations, publication-preflight (specialist agents with tools).
Code: `tests/test_presentation_builder.py`

## User Scenarios & Testing

### User Story 1 - Build outline, draft talk track, and render slides (Priority: P1)

A content orchestrator needs to outline and draft a talk track, render it as Marp presentation slides, and run a final readiness check. This workflow never publishes or presents the slides.

**Acceptance Scenarios**.

1. **Given** a topic, audience, objective, length constraints, and voice guide, **When** the orchestrator loads presentation-builder, ** Then** it builds the outline with content-outline-builder (approved_outline covers every stated objective), drafts the talk track with content-draft-writer (talk_track_draft follows outline order and voice guide), renders as Marp slides with marp-presentations, and runs a publication-preflight check.

## Edge Cases

- No topic provided: ask user for a topic.
- Outline generation fails: retry with different parameters.
- Marp rendering fails: check slide format and retry.

## Requirements

- **FR-001**: The workflow composes four specialist skills in sequential mode. Rows: `US-PRESENTATION-BUILDER-R001`, `US-PRESENTATION-BUILDER-R001.1` to `.4`.
- **FR-002**: The workflow enforces approved outline covers every stated objective. Rows: `US-PRESENTATION-BUILDER-R002`.
- **FR-003**: The workflow never publishes content. Rows: `US-PRESENTATION-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow outlines, drafts, renders, and prefights. Rows: `US-PRESENTATION-BUILDER-R001.1` through `.4`.
- **SC-002**: Approved outline covers every stated objective. Rows: `US-PRESENTATION-BUILDER-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All four specialist skills are accessible.

## Why a new spec

No spec owns the presentation-builder skill that builds and renders Marp presentation slides.

## Scope and interfaces

In scope: the presentation-builder skill and its four composed steps.

Out of scope: the individual presentation topics, the Marp renderer, and the specialist skills.
