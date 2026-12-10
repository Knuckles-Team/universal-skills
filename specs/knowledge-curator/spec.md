# US-KNOWLEDGE-CURATOR — Scheduled knowledge curation agent

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/knowledge-curator/`
Part: skills.library — Skill library
Depends-on: knowledge.curation.inputs, knowledge.flag.list, knowledge.flag.raise (MCP operations).
Code: `tests/test_knowledge_curator.py`

## User Scenarios & Testing

### User Story 1 - Curate open knowledge flags (Priority: P1)

A background agent needs to read open knowledge flags, traces and source changes, fix every flag with the smallest edit, and send each edit as a proposal. The curator never edits a skill or an entry directly — it always sends a proposal.

**Acceptance Scenarios**:.

1. **Given** open knowledge flags, linked traces and source changes, ** When** the curator runs, ** Then** it reads the inputs, groups flags by target, reads the linked traces and source text, decides the smallest edit that fixes every flag of the group, and sends it as a proposal.
2. **Given** the workflow output, ** When** the test reads the goal section, ** Then** it finds the four-step flow: read inputs → group by target → read traces/sources → decide smallest edit.

### User Story 2 - Enforce proposal-only editing (Priority: P1)

The curator never edits a skill or an entry directly. Every edit is sent as a proposal for the engine to check.

**Acceptance Scenarios**:.

1. **Given** a knowledge flag, ** When** the curator fixes it, ** Then** it sends a proposal, never edits directly.
2. **Given** the skill text, ** When** the test checks for direct edits, ** Then** it finds the explicit "Never edit a skill or an entry directly" prohibition.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a flag has no linked trace, ** When** the curator detects this, ** Then** it skips the flag and reports it as unresolvable.
2. **Given** a trace is inaccessible, ** When** the curator detects this, ** Then** it notes the inaccessible trace and continues with other flags.
3. **Given** the smallest edit is ambiguous, ** When** the curator detects this, ** Then** it sends two proposals with different edits and lets the engine choose.

## Edge Cases

- Flag has no linked trace: skip and report as unresolvable.
- Trace inaccessible: note it and continue.
- Ambiguous smallest edit: send two proposals.

## Requirements

- **FR-001**: The skill follows the four-step curation flow. Rows: `US-KNOWLEDGE-CURATOR-R001`, `US-KNOWLEDGE-CURATOR-R001.1` to `.4`.
- **FR-002**: The skill enforces proposal-only editing. Rows: `US-KNOWLEDGE-CURATOR-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-KNOWLEDGE-CURATOR-R003`.

## Success Criteria

- **SC-001**: The skill follows all four steps. Rows: `US-KNOWLEDGE-CURATOR-R001.1` through `.4`.
- **SC-002**: The skill never edits directly, always sends proposals. Rows: `US-KNOWLEDGE-CURATOR-R002`.

## Assumptions

- The knowledge.curation.inputs and knowledge.flag.list MCP operations are available.
- The engine checks proposals for contradictions.

## Why a new spec

No spec owns the knowledge-curator background agent that curates open knowledge flags via proposals.

## Scope and interfaces

In scope: the knowledge-curator skill, its four-step flow, and proposal-only enforcement.

Out of scope: the knowledge.curation.inputs and knowledge.flag operations, the engine proposal checker, and the individual skills/entries being curated.
