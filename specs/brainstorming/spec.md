# US-BRAINSTORMING — Structured ideation and design before implementation

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/brainstorming/`
Part: skills.library — Skill library
Depends-on: AskUserQuestion, collaborative dialogue.
Code: `tests/test_brainstorming.py`

## User Scanners & Testing

### User Story 1 - Explore context, ask clarifying questions, propose approaches, present design, get approval (Priority: P1)

An implementer needs structured ideation and design: turn ideas into fully-formed designs through collaborative dialogue, explore project context, ask clarifying questions one at a time, propose approaches with trade-offs, present a design, and get approval before any implementation.

**Acceptance Scanners**.

1. **Given** a new feature or component, ** When** the implementer loads brainstorming, ** Then** it explores the project context (current state, goals, constraints), asks clarifying questions one at a time (one question per turn), proposes approaches with trade-offs (multiple options evaluated), presents a design (design document or plan), and gets user approval before writing any code, scaffolding any project, or taking any implementation action.

## Edge Cases

- User wants immediate implementation: still present design first.
- Context insufficient: ask clarifying question.
- Design rejected: revise and present again.

## Requirements

- **FR-001**: The workflow invokes six phases: context, questions, proposals, design, approval, implementation. Rows: `US-BRAINSTORMING-R001`, `US-BRAINSTORMING-R001.1` to `.6`.
- **FR-002**: The workflow enforces one question at a time. Rows: `US-BRAINSTORMING-R002`.
- **FR-003**: The workflow enforces no code until design is approved. Rows: `US-BRAINSTORMING-R003`.

## Success Criteria

- **SC-001**: The workflow explores context, asks questions, proposes, designs, approves, and implements. Rows: `US-BRAINSTORMING-R001.1` through `.6`.
- **SC-002**: No code is written until design is approved. Rows: `US-BRAINSTORMING-R003`.

## Assumptions

- The user is available for collaborative dialogue.

## Why a new spec

No spec owns the brainstorming skill that performs structured ideation and design before implementation.

## Scope and interfaces

In scope: the brainstorming skill and its six phases.

Out of scope: the individual designs, the collaborative dialogue, and the implementation actions.
