# US-EMAIL-CAMPAIGN-BUILDER — Draft and preflight review-ready email campaign copy

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/email-campaign-builder/`
Part: skills.library — Skill library
Depends-on: content-outline-builder, content-draft-writer, copy-editor, publication-preflight (specialist agents with tools).
Code: `tests/test_email_campaign_builder.py`

## User Scenarios & Testing

### User Story 1 - Outline, draft, edit, and preflight an email campaign (Priority: P1)

A content orchestrator needs to outline, draft, and edit sourced email campaign copy and run a final readiness check. This workflow never sends or schedules the campaign.

**Acceptance Scenarios**.

1. **Given** a campaign objective, audience segment, voice guide, and publication requirements, **When** the orchestrator loads email-campaign-builder, **Then** it composes the atomic skills (content-outline-builder → content-draft-writer → copy-editor → publication-preflight) without adding sending or scheduling logic, and produces review-ready campaign copy.

## Edge Cases

- No campaign objective: ask user for one.
- Draft generation fails: retry with different parameters.
- Copy editing fails: retry with different voice.

## Requirements

- **FR-001**: The workflow composes four specialist skills in sequential mode. Rows: `US-EMAIL-CAMPAIGN-BUILDER-R001`, `US-EMAIL-CAMPAIGN-BUILDER-R001.1` to `.4`.
- **FR-002**: The workflow never sends or schedules campaigns. Rows: `US-EMAIL-CAMPAIGN-BUILDER-R002`.
- **FR-003**: The workflow enforces audience segmentation. Rows: `US-EMAIL-CAMPAIGN-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow outlines, drafts, edits, and prefights. Rows: `US-EMAIL-CAMPAIGN-BUILDER-R001.1` through `.4`.
- **SC-002**: Campaign is never sent by this workflow. Rows: `US-EMAIL-CAMPAIGN-BUILDER-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All four specialist skills are accessible.

## Why a new spec

No spec owns the email-campaign-builder skill that drafts and prefights review-ready email campaigns.

## Scope and interfaces

In scope: the email-campaign-builder skill and its four composed steps.

Out of scope: the individual email copy, the specialist skills, and the email sending systems.
