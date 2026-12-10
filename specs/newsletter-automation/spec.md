# US-NEWSLETTER-AUTOMATION — Research and draft a review-ready newsletter issue

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/newsletter-automation/`
Part: skills.library — Skill library
Depends-on: web-search, content-outline-builder, content-draft-writer, citation-auditor, copy-editor, publication-preflight (specialist agents with tools).
Code: `tests/test_newsletter_automation.py`

## User Scenarios & Testing

### User Story 1 - Research, outline, draft, verify, edit, and preflight a newsletter (Priority: P1)

A content orchestrator needs to research, outline, draft, verify, and edit a sourced newsletter issue and run a final readiness check. This workflow never sends or schedules the newsletter.

**Acceptance Scenarios**.

1. **Given** a topic, audience, objective, voice guide, citation style, and publication requirements, **When** the orchestrator loads newsletter-automation, **Then** it composes the atomic skills (web-search → content-outline-builder → content-draft-writer → citation-auditor → copy-editor → publication-preflight) without adding sending or scheduling logic, and produces a review-ready newsletter issue.

## Edge Cases

- No topic provided: ask user for a topic.
- Draft generation fails: retry with different parameters.
- Citation audit fails: note and continue.

## Requirements

- **FR-001**: The workflow composes six specialist skills in sequential mode. Rows: `US-NEWSLETTER-AUTOMATION-R001`, `US-NEWSLETTER-AUTOMATION-R001.1` to `.6`.
- **FR-002**: The workflow never sends or schedules content. Rows: `US-NEWSLETTER-AUTOMATION-R002`.
- **FR-003**: The workflow enforces citation style compliance. Rows: `US-NEWSLETTER-AUTOMATION-R003`.

## Success Criteria

- **SC-001**: The workflow researches, outlines, drafts, verifies, edits, and prefights. Rows: `US-NEWSLETTER-AUTOMATION-R001.1` through `.6`.
- **SC-002**: Content is never sent by this workflow. Rows: `US-NEWSLETTER-AUTOMATION-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All six specialist skills are accessible.

## Why a new spec

No spec owns the newsletter-automation skill that produces review-ready newsletter issues.

## Scope and interfaces

In scope: the newsletter-automation skill and its six composed steps.

Out of scope: the individual newsletter topics, the specialist skills, and the email sending systems.
