# US-MEME-FACTORY-PIPELINE — Draft meme caption and render visual composition

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/meme-factory-pipeline/`
Part: skills.library — Skill library
Depends-on: content-draft-writer, canvas-design, publication-preflight (specialist agents with tools).
Code: `tests/test_meme_factory_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Draft caption and render meme image (Priority: P1)

A content orchestrator needs to draft caption copy and render it composed onto a visual asset, then run a final readiness check. This workflow never posts or schedules the meme.

**Acceptance Scenarios**.

1. **Given** a topic/reference and voice guide, **When** the orchestrator loads meme-factory-pipeline, **Then** it invokes content-draft-writer with the topic, reference, and voice guide (caption_draft is non-empty), invokes canvas-design with caption_draft (meme_image is non-empty), and runs a publication-preflight check.

## Edge Cases

- No topic provided: ask user for a topic.
- Caption draft empty: retry with different parameters.
- Canvas design fails: retry with simpler design.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-MEME-FACTORY-PIPELINE-R001`, `US-MEME-FACTORY-PIPELINE-R001.1` to `.3`.
- **FR-002**: The workflow enforces non-empty caption and image output. Rows: `US-MEME-FACTORY-PIPELINE-R002`.
- **FR-003**: The workflow never posts or schedules content. Rows: `US-MEME-FACTORY-PIPELINE-R003`.

## Success Criteria

- **SC-001**: The workflow drafts caption, renders meme, and prefights. Rows: `US-MEME-FACTORY-PIPELINE-R001.1` through `.3`.
- **SC-002**: Caption draft and meme image are both non-empty. Rows: `US-MEME-FACTORY-PIPELINE-R002`.

## Assumptions

- The content-orchestrator agent is available.
- content-draft-writer and canvas-design skills are accessible.

## Why a new spec

No spec owns the meme-factory-pipeline skill that drafts captions and renders meme images.

## Scope and interfaces

In scope: the meme-factory-pipeline skill and its three steps.

Out of scope: the individual meme topics, the specialist skills, and the social media platforms.
