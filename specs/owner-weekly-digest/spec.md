# US-OWNER-WEEKLY-DIGEST — Gather pending approvals, KPIs, overdue obligations, and open incidents

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/owner-weekly-digest/`
Part: skills.library — Skill library
Depends-on: arbora act/op, lgtm-grafana-dashboards, plane-my-priority-queue, mattermost-channel-messaging.
Code: `tests/test_owner_weekly_digest.py`

## User Scanners & Testing

### User Story 1 - Generate weekly owner digest with approvals, KPIs, obligations, incidents (Priority: P1)

An operator needs to gather pending approvals, KPIs, overdue obligations, and open incidents for one week and write a digest in the profile language. Uses the publish gate — posting outside the owner channel needs a grant.

**Acceptance Scanners**.

1. **Given** a week's period, ** When** the operator loads owner-weekly-digest, ** Then** it gathers pending approvals (act op=queue.read_pending, returns items with priority and age), reads KPIs (act op=kpi.read, returns KPI values for the period), checks overdue obligations (act op=compliance.overdue, returns lapsed obligations), and lists open incidents (act op=incidents.list, returns open incidents).

## Edge Cases

- Period not found: ask user for valid dates.
- KPI read fails: retry with different KPI source.
- Digest generation fails: retry with different format.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-OWNER-WEEKLY-DIGEST-R001`, `US-OWNER-WEEKLY-DIGEST-R001.1` to `.4`.
- **FR-002**: The workflow enforces the publish gate before posting. Rows: `US-OWNER-WEEKLY-DIGEST-R002`.
- **FR-003**: The workflow writes the digest in profile language. Rows: `US-OWNER-WEEKLY-DIGEST-R003`.

## Success Criteria

- **SC-001**: The workflow gathers approvals, KPIs, obligations, and incidents. Rows: `US-OWNER-WEEKLY-DIGEST-R001.1` through `.4`.
- **SC-002**: Publish gate enforces before posting. Rows: `US-OWNER-WEEKLY-DIGEST-R002`.

## Assumptions

- The arbora MCP server is accessible.
- LGTM Grafana, Plane, and Mattermost are configured.

## Why a new spec

No spec owns the owner-weekly-digest skill that generates weekly owner digests.

## Scope and interfaces

In scope: the owner-weekly-digest skill and its four steps.

Out of scope: the individual KPIs, the arbora act/op calls, and the monitored systems.
