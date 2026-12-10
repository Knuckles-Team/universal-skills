# US-VIDEO-CONTENT-PIPELINE — Draft video script and produce edited video asset

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/video-content-pipeline/`
Part: skills.library — Skill library
Depends-on: content-outline-builder, content-draft-writer, creative-media, publication-preflight (specialist agents with tools).
Code: `tests/test_video_content_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Outline, draft, produce, and preflight a video (Priority: P1)

A content orchestrator needs to outline and draft a video script, produce the edited video asset, and run a final readiness check. This workflow never publishes or uploads the video.

**Acceptance Scenarios**.

1. **Given** a topic, audience, length constraints, and voice guide, **When** the orchestrator loads video-content-pipeline, ** Then** it builds the outline by invoking content-outline-builder (approved_outline is returned), writes the script with content-draft-writer using approved_outline (video_script is returned), produces the edited video asset with creative-media, and runs a publication-preflight check.

## Edge Cases

- No topic provided: ask user for a topic.
- Script generation fails: retry with different parameters.
- Video production fails: check media format and retry.

## Requirements

- **FR-001**: The workflow composes four specialist skills in sequential mode. Rows: `US-VIDEO-CONTENT-PIPELINE-R001`, `US-VIDEO-CONTENT-PIPELINE-R001.1` to `.4`.
- **FR-002**: The workflow never publishes content. Rows: `US-VIDEO-CONTENT-PIPELINE-R002`.
- **FR-003**: The workflow enforces length constraints. Rows: `US-VIDEO-CONTENT-PIPELINE-R003`.

## Success Criteria

- **SC-001**: The workflow outlines, drafts, produces, and prefights. Rows: `US-VIDEO-CONTENT-PIPELINE-R001.1` through `.4`.
- **SC-002**: Content is never published by this workflow. Rows: `US-VIDEO-CONTENT-PIPELINE-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All four specialist skills are accessible.

## Why a new spec

No spec owns the video-content-pipeline skill that drafts video scripts and produces edited video assets.

## Scope and interfaces

In scope: the video-content-pipeline skill and its four composed steps.

Out of scope: the individual video topics, the creative-media skill, and the publication systems.
