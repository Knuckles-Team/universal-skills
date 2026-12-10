# US-COPY-EDITOR — Edit a draft for clarity, coherence, grammar, and style

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CONTENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/copy-editor/`
Part: skills.library — Skill library
Depends-on: draft, voice/style guide.
Code: `tests/test_copy_editor.py`

## User Scanners & Testing

### User Story 1 - Edit an existing draft for clarity, grammar, and style (Priority: P1)

A copy editor needs to edit an existing draft for clarity, coherence, concision, grammar, terminology, and adherence to a supplied voice or style guide without changing its supported meaning. Does not research, verify citations, add new factual claims, or publish.

**Acceptance Scanners**.

1. **Given** a draft and a voice/style guide, ** When** the editor loads copy-editor, ** Then** it edits the draft (corrects grammar/spelling/punctuation/syntax/repetition/ambiguity/weak transitions, normalizes terminology/capitalization/headings/lists/style-guide conventions, tightens prose without deleting qualifications or uncertainty, preserves citation anchors and quoted meaning, flags suspected factual/legal/medical/financial/policy problems rather than resolving them through unsourced rewriting).

## Edge Cases

- Suspected factual problem: flag rather than resolve.
- Quotation needs improvement: do not "improve" a quotation.
- Style guide missing: use default conventions.

## Requirements

- **FR-001**: The workflow enforces all editing boundaries. Rows: `US-COPY-EDITOR-R001`, `US-COPY-EDITOR-R001.1` to `.6`.
- **FR-002**: The workflow enforces citation anchor preservation. Rows: `US-COPY-EDITOR-R002`.
- **FR-003**: The workflow flags suspected problems rather than resolving them. Rows: `US-COPY-EDITOR-R003`.

## Success Criteria

- **SC-001**: The workflow edits the draft within all boundaries. Rows: `US-COPY-EDITOR-R001.1` through `.6`.
- **SC-002**: Citation anchors are preserved. Rows: `US-COPY-EDITOR-R002`.

## Assumptions

- The draft and voice/style guide are available.

## Why a new spec

No spec owns the copy-editor skill that edits drafts for clarity, grammar, and style.

## Scope and interfaces

In scope: the copy-editor skill and its editing boundaries.

Out of scope: the individual drafts, the voice/style guides, and the editing rules.
