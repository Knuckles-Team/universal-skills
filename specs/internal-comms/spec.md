# US-INTERNAL-COMS — Create internal communications: all-hands, announcements, memos, agendas

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `PRODUCT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/internal-comms/`
Part: skills.library — Skill library
Depends-on: communication templates, internal comms guidelines.
Code: `tests/test_internal_comms.py`

## User Scanners & Testing

### User Story 1 - Craft internal communications for all-hands, announcements, memos, and status updates (Priority: P1)

A product manager needs to create internal communications: all-hands presentations, team announcements, project status updates, async memos, meeting agendas, and executive briefings. Use when crafting messages from leadership, team updates, or structured internal documents. Do not use for external-facing marketing or customer communications.

**Acceptance Scanners**.

1. **Given** an internal comms request, ** When** the manager loads internal-comms, ** Then** it picks the communication type (Announcements: Team/Company-wide with Purpose/Context/Action structure; All-Hands: with agenda and talking points; Project Status: with milestones and blockers; Async Memo: with purpose/background/decision/action items; Meeting Agenda: with attendees/time/location/agenda items; Executive Briefing: with context/recommendation/ask), and crafts the communication using the appropriate structure.

## Edge Cases

- Communication type unclear: ask user to specify.
- Missing context: ask user for required fields.
- Sensitive content: flag for review before distributing.

## Requirements

- **FR-001**: The workflow supports six internal comms types. Rows: `US-INTERNAL-COMS-R001`, `US-INTERNAL-COMS-R001.1` to `.6`.
- **FR-002**: The workflow enforces internal-only: no external-facing marketing or customer communications. Rows: `US-INTERNAL-COMS-R002`.
- **FR-003**: The workflow uses the appropriate structure for each type. Rows: `US-INTERNAL-COMS-R003`.

## Success Criteria

- **SC-001**: The workflow supports all six internal comms types. Rows: `US-INTERNAL-COMS-R001.1` through `.6`.
- **SC-002**: Internal-only enforcement: no external-facing marketing. Rows: `US-INTERNAL-COMS-R002`.

## Assumptions

- Internal comms templates and guidelines are available.

## Why a new spec

No spec owns the internal-comms skill that creates internal communications.

## Scope and interfaces

In scope: the internal-comms skill and its six comms types.

Out of scope: the individual communications, the templates, and the guidelines.
