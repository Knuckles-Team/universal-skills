# US-AUTONOMOUS-CONTENT-PIPELINE — Unattended batch content drafting and readiness review

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/autonomous-content-pipeline/`
Part: skills.library — Skill library
Depends-on: web-search, content-outline-builder, content-draft-writer, citation-auditor, copy-editor, publication-preflight (specialist agents with tools).
Code: `tests/test_autonomous_content_pipeline.py`

## User Scenarios & Testing

### User Story 1 - Unattended batch content drafting from topic list (Priority: P1)

A content orchestrator needs to research, outline, draft, verify, edit, and preflight a batch of sourced content pieces unattended, without adding editorial or publication logic. This workflow never publishes.

**Acceptance Scenarios**.

1. **Given** a topic list, audience, objective, and publication requirements, **When** the orchestrator loads autonomous-content-pipeline, **Then** it composes the atomic skills (web-search → content-outline-builder → content-draft-writer → citation-auditor → copy-editor → publication-preflight) without adding editorial or publication logic, and produces review-ready drafts for each topic.

## Edge Cases

- No topics provided: ask user for a topic list.
- Draft generation fails: retry with different parameters.
- Citation audit fails: note and continue.

## Requirements

- **FR-001**: The workflow composes six specialist skills in sequential mode. Rows: `US-AUTONOMOUS-CONTENT-PIPELINE-R001`, `US-AUTONOMOUS-CONTENT-PIPELINE-R001.1` to `.6`.
- **FR-002**: The workflow never publishes content. Rows: `US-AUTONOMOUS-CONTENT-PIPELINE-R002`.
- **FR-003**: The workflow processes batch topics without manual handoffs. Rows: `US-AUTONOMOUS-CONTENT-PIPELINE-R003`.

## Success Criteria

- **SC-001**: The workflow researches, outlines, drafts, verifies, edits, and prefights. Rows: `US-AUTONOMOUS-CONTENT-PIPELINE-R001.1` through `.6`.
- **SC-002**: Content is never published by this workflow. Rows: `US-AUTONOMOUS-CONTENT-PIPELINE-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All six specialist skills (web-search, content-outline-builder, content-draft-writer, citation-auditor, copy-editor, publication-preflight) are accessible.

## Why a new spec

No spec owns the autonomous-content-pipeline skill that produces review-ready drafts from a topic list.

## Scope and interfaces

In scope: the autonomous-content-pipeline skill and its six composed steps.

Out of scope: the individual content topics, the specialist skills, and the publication systems.
