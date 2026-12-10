# US-PODCAST-SHOW-NOTES — Draft review-ready show notes from episode transcript

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/podcast-show-notes/`
Part: skills.library — Skill library
Depends-on: content-outline-builder, content-draft-writer, copy-editor, publication-preflight (specialist agents with tools).
Code: `tests/test_podcast_show_notes.py`

## User Scenarios & Testing

### User Story 1 - Draft show notes from a podcast transcript (Priority: P1)

A content orchestrator needs to outline, draft, and edit show notes from a supplied episode transcript and run a final readiness check. This workflow never publishes or uploads the show notes.

**Acceptance Scenarios**.

1. **Given** an episode transcript, audience, voice guide, and publication requirements, **When** the orchestrator loads podcast-show-notes, ** Then** it invokes content-outline-builder with the workflow inputs and episode transcript (approved_outline is non-empty), composes the remaining skills (content-draft-writer → copy-editor → publication-preflight) without adding transcription logic, and produces review-ready show notes.

## Edge Cases

- No transcript provided: ask user for a transcript.
- Outline generation fails: retry with different parameters.
- Draft generation fails: retry with different parameters.

## Requirements

- **FR-001**: The workflow composes four specialist skills in sequential mode. Rows: `US-PODCAST-SHOW-NOTES-R001`, `US-PODCAST-SHOW-NOTES-R001.1` to `.4`.
- **FR-002**: The workflow never publishes content. Rows: `US-PODCAST-SHOW-NOTES-R002`.
- **FR-003**: The workflow does not add transcription logic. Rows: `US-PODCAST-SHOW-NOTES-R003`.

## Success Criteria

- **SC-001**: The workflow outlines, drafts, edits, and prefights. Rows: `US-PODCAST-SHOW-NOTES-R001.1` through `.4`.
- **SC-002**: Show notes are never published by this workflow. Rows: `US-PODCAST-SHOW-NOTES-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All four specialist skills are accessible.

## Why a new spec

No spec owns the podcast-show-notes skill that drafts review-ready show notes from transcripts.

## Scope and interfaces

In scope: the podcast-show-notes skill and its four composed steps.

Out of scope: the individual transcripts, the specialist skills, and the podcast platforms.
