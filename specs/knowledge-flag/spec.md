# US-KNOWLEDGE-FLAG — Flag missing or wrong knowledge

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/knowledge-flag/`
Part: skills.library — Skill library
Depends-on: knowledge.flag.raise, knowledge.flag.list (MCP operations).
Code: `tests/test_knowledge_flag.py`

## User Scenarios & Testing

### User Story 1 - Flag knowledge gaps or errors (Priority: P1)

An agent that finds a gap or an error in knowledge must say so. This skill shows when and how to call the knowledge flag operation. Use when a skill, a definition or a data-access note was wrong, out of date or absent.

**Acceptance Scenarios**:.

1. **Given** a knowledge gap or error, ** When** the agent calls knowledge-flag, ** Then** it compares the task source with the knowledge given, checks no open flag names the same target, raises the flag with the target/kind/observation/correction, and continues the task marking the uncertain fact as unconfirmed.
2. **Given** the workflow output, ** When** the test reads the goal section, ** Then** it finds the four-step flow: notice → check no existing flag → raise → continue.

### User Story 2 - Prevent duplicate flags (Priority: P1)

The skill must check that no open flag names the same target before raising a new one.

**Acceptance Scenarios**:.

1. **Given** an existing open flag for the same target, ** When** the skill checks, ** Then** it does not raise a duplicate and continues with the best available knowledge.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** knowledge.flag.list fails, ** When** the curator detects this, ** Then** it raises the flag anyway and notes the potential duplicate.
2. **Given** knowledge.flag.raise fails, ** When** the curator detects this, ** Then** it notes the failure and continues the task with unconfirmed knowledge.
3. **Given** the knowledge is both missing and wrong, ** When** the curator detects this, ** Then** it raises one flag noting both issues.

## Edge Cases

- No existing flag check fails: raise anyway, note potential duplicate.
- Flag raise fails: note and continue.
- Both missing and wrong: one flag noting both.

## Requirements

- **FR-001**: The skill follows the four-step flagging flow. Rows: `US-KNOWLEDGE-FLAG-R001`, `US-KNOWLEDGE-FLAG-R001.1` to `.4`.
- **FR-002**: The skill prevents duplicate flags by checking before raising. Rows: `US-KNOWLEDGE-FLAG-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-KNOWLEDGE-FLAG-R003`.

## Success Criteria

- **SC-001**: The skill follows all four steps. Rows: `US-KNOWLEDGE-FLAG-R001.1` through `.4`.
- **SC-002**: The skill checks for existing flags before raising. Rows: `US-KNOWLEDGE-FLAG-R002`.

## Assumptions

- The knowledge.flag.raise and knowledge.flag.list MCP operations are available.
- The flag id is returned by the raise operation.

## Why a new spec

No spec owns the knowledge-flag capability that flags missing or wrong knowledge.

## Scope and interfaces

In scope: the knowledge-flag skill, its four-step flow, and failure recovery cases.

Out of scope: the knowledge.flag MCP operations, the curator agent, and the individual knowledge entries.
