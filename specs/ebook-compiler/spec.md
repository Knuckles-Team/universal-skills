# US-EBOOK-COMPILER — Multi-chapter manuscript drafting and compilation

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SOCIAL-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/ebook-compiler/`
Part: skills.library — Skill library
Depends-on: content-outline-builder, content-draft-writer, copy-editor, document-tools, publication-preflight (specialist agents with tools).
Code: `tests/test_ebook_compiler.py`

## User Scenarios & Testing

### User Story 1 - Draft, edit, and compile a multi-chapter ebook (Priority: P1)

A content orchestrator needs to outline, draft, and edit a multi-chapter manuscript, merge chapters into one compiled document, and run a final readiness check. This workflow never publishes or uploads the ebook.

**Acceptance Scenarios**.

1. **Given** a chapter outline list, audience, voice guide, and publication requirements, **When** the orchestrator loads ebook-compiler, **Then** it composes the atomic skills (content-outline-builder → content-draft-writer → copy-editor → document-tools → publication-preflight) without adding new binding or formatting logic, and produces a review-ready compiled ebook.

## Edge Cases

- No chapter list provided: ask user for a chapter outline.
- Draft generation fails: retry with different parameters.
- Compilation fails: check chapter order and retry.

## Requirements

- **FR-001**: The workflow composes five specialist skills in sequential mode. Rows: `US-EBOOK-COMPILER-R001`, `US-EBOOK-COMPILER-R001.1` to `.5`.
- **FR-002**: The workflow never publishes content. Rows: `US-EBOOK-COMPILER-R002`.
- **FR-003**: The workflow compiles chapters into one document. Rows: `US-EBOOK-COMPILER-R003`.

## Success Criteria

- **SC-001**: The workflow outlines, drafts, edits, compiles, and prefights. Rows: `US-EBOOK-COMPILER-R001.1` through `.5`.
- **SC-002**: Content is never published by this workflow. Rows: `US-EBOOK-COMPILER-R002`.

## Assumptions

- The content-orchestrator agent is available.
- All five specialist skills are accessible.

## Why a new spec

No spec owns the ebook-compiler skill that drafts, edits, and compiles multi-chapter ebooks.

## Scope and interfaces

In scope: the ebook-compiler skill and its five composed steps.

Out of scope: the individual chapters, the specialist skills, and the publication systems.
