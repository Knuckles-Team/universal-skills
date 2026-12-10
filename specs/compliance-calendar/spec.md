# US-COMPLIANCE-CALENDAR — Track compliance obligations with recurrence, reminders, and evidence

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/compliance-calendar/`
Part: skills.library — Skill library
Depends-on: arbora act/op, legal-peripherals-entity-compliance-tracker, legal-peripherals-compliance-watch, paperless-ngx-document-management.
Code: `tests/test_compliance_calendar.py`

## User Scanners & Testing

### User Story 1 - Track obligations with recurrence, raise reminders, list overdue (Priority: P1)

An operator needs to keep compliance obligations with recurrence rules, raise reminders, attach evidence when complete, and list overdue obligations. Uses the publish gate to verify evidence before marking complete.

**Acceptance Scanners**.

1. **Given** a set of compliance obligations, ** When** the operator loads compliance-calendar, ** Then** it reads obligations from the profile (act op=compliance.tracker_read, response returns each obligation with status), checks upcoming due dates (act op=compliance.watch, lists upcoming and overdue items), marks an obligation complete only after the publish gate (verifies evidence is present), and lists overdue items (act op=compliance.overdue, returns lapsed obligations).

## Edge Cases

- Obligation not found: ask user for valid obligation name.
- Evidence missing at publish gate: ask user to provide.
- Tracker read fails: retry with different params.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-COMPLIANCE-CALENDAR-R001`, `US-COMPLIANCE-CALENDAR-R001.1` to `.4`.
- **FR-002**: The workflow enforces the publish gate before marking complete. Rows: `US-COMPLIANCE-CALENDAR-R002`.
- **FR-003**: The workflow verifies evidence before completing. Rows: `US-COMPLIANCE-CALENDAR-R003`.

## Success Criteria

- **SC-001**: The workflow reads, checks, marks complete, and lists overdue. Rows: `US-COMPLIANCE-CALENDAR-R001.1` through `.4`.
- **SC-002**: Publish gate enforces evidence before completing. Rows: `US-COMPLIANCE-CALENDAR-R002`.

## Assumptions

- The arbora MCP server is accessible.
- Legal peripherals and paperless-ngx are configured.

## Why a new spec

No spec owns the compliance-calendar skill that tracks compliance obligations.

## Scope and interfaces

In scope: the compliance-calendar skill and its four steps.

Out of scope: the individual obligations, the arbora act/op calls, and the legal peripherals.
