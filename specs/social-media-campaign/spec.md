# US-SOCIAL-MEDIA-CAMPAIGN — Draft social post copy and render visual assets

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/social-media-campaign/`
Part: skills.library — Skill library
Depends-on: content-outline-builder, content-draft-writer, copy-editor, canvas-design, publication-preflight (specialist agents with tools).
Code: `tests/test_social_media_campaign.py`

## User Scenarios & Testing

### User Story 1 - Outline, draft, edit, render, and preflight social posts (Priority: P1)

A content orchestrator needs to outline, draft, and edit sourced social post copy, render matching visual assets, and run a final readiness check. This workflow never posts or schedules the campaign.

**Acceptance Scenarios**.

1. **Given** a campaign objective, audience, channel constraints, and voice guide, **When** the orchestrator loads social-media-campaign, ** Then** it composes the atomic skills (content-outline-builder → content-draft-writer → copy-editor → canvas-design → publication-preflight) without adding posting or scheduling logic, and produces review-ready social posts with matching visual assets.

## Edge Cases

- No campaign objective: ask user for one.
- Draft generation fails: retry with different parameters.
- Canvas design fails: retry with simpler design.

## Requirements

- **FR-001**: The workflow composes five specialist skills in sequential mode. Rows: `US-SOCIAL-MEDIA-CAMPAIGN-R001`, `US-SOCIAL-MEDIA-CAMPAIGN-R001.1` to `.5`.
- **FR-002**: The workflow never posts or schedules content. Rows: `US-SOCIAL-MEDIA-CAMPAIGN-R002`.
- **FR-003**: The workflow renders matching visual assets for each post. Rows: `US-SOCIAL-MEDIA-CAMPAIGN-R003`.

## Success Criteria

- **SC-001**: The workflow outlines, drafts, edits, renders visuals, and prefights. Rows: `US-SOCIAL-MEDIA-CAMPAIGN-R001.1` through `.5`.
- **SC-002**: Content is never posted by this workflow. Rows: `US-SOCIAL-MEDIA-CAMPAIGN-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All five specialist skills are accessible.

## Why a new spec

No spec owns the social-media-campaign skill that drafts social posts with matching visual assets.

## Scope and interfaces

In scope: the social-media-campaign skill and its five composed steps.

Out of scope: the individual social posts, the visual assets, the specialist skills, and the social media platforms.
