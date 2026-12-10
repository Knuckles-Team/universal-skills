# US-SESSION-HANDOFF — Create and restore comprehensive context handoff documents

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CORE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/session-handoff/`
Part: skills.library — Skill library
Depends-on: arbora write/ask tools, workstream.checkpoint, workstream.get.
Code: `tests/test_session_handoff.py`

## User Scanners & Testing

### User Story 1 - Create and restore agent session handoff documents (Priority: P1)

An operator needs to create and restore comprehensive context handoff documents for agent session transfers: create handoff when context is full or a milestone is complete, restore when resuming from a previous session. Solves the long-running agent context exhaustion problem.

**Acceptance Scanners**.

1. **Given** a handoff need, ** When** the operator loads session-handoff, ** Then** it handoffs (write op=workstream.checkpoint with harness_session_id, summary <= 2000 chars: what was done/what is left/decisions taken, run_ids, trigger=manual), resumes (ask op=workstream.get with workspace_root, returns checkpoint), and uses arbora workstream path when arbora is connected (canopy skill referenced).

## User Scanners & Testing

### Triggers

- "create handoff", "save state", "context is full", "I need to pause", "load handoff", "resume where we left off"
- Proactively after 5+ file edits or complex multi-step work

## Edge Cases

- Workstream check fails: retry with different params.
- Workstream get fails: check workspace_root and retry.

## Requirements

- **FR-001**: The workflow invokes two operations: handoff (write) and resume (ask). Rows: `US-SESSION-HANDOFF-R001`, `US-SESSION-HANDOFF-R001.1` to `.2`.
- **FR-002**: The workflow enforces summary is <= 2000 characters. Rows: `US-SESSION-HANDOFF-R002`.
- **FR-003**: The workflow uses arbora workstream path when arbora is connected. Rows: `US-SESSION-HANDOFF-R003`.

## Success Criteria

- **SC-001**: The workflow handoffs and resumes. Rows: `US-SESSION-HANDOFF-R001.1` through `.2`.
- **SC-002**: Summary is <= 2000 characters. Rows: `US-SESSION-HANDOFF-R002`.

## Assumptions

- The arbora MCP engine is accessible (for workstream operations).

## Why a new spec

No spec owns the session-handoff skill that creates and restores agent session handoff documents.

## Scope and interfaces

In scope: the session-handoff skill and its two operations.

Out of scope: the individual handoff documents, the arbora engine, and the workstream operations.
