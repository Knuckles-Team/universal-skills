# US-UNIFIED-TICKET-FETCHER — Connect to Jira, Plane, and ServiceNow, aggregate assigned tickets

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/unified-ticket-fetcher/`
Part: skills.library — Skill library
Depends-on: unified-task-tracker (tool for orchestrating multi-provider authentication).
Code: `tests/test_unified_ticket_fetcher.py`

## User Scanners & Testing

### User Story 1 - Aggregate assigned tickets from Jira, Plane, and ServiceNow (Priority: P1)

An operator needs to connect to Jira, Plane, and ServiceNow, aggregate assigned tickets, and output standardized tasks: resolve credentials, poll all providers, aggregate payloads, drop completed items, normalize to unified schema, and sort by priority.

**Acceptance Scanners**.

1. **Given** a set of providers, ** When** the operator loads unified-ticket-fetcher, ** Then** it resolves credentials and polls Jira, Plane, and ServiceNow (unified-task-tracker orchestrates auth, raw_payloads has an entry per configured provider), aggregates the payloads and drops completed items (aggregated_list is non-empty, failed_providers names any failures), and normalizes to the unified schema (status is SUCCESS, task_count equals length of normalized_tasks).

## User Scanners & Testing

### Requirements

- raw_payloads has an entry per configured provider.
- aggregated_list is non-empty (completed items dropped).
- status is SUCCESS and task_count equals normalized_tasks length.

### Edge Cases

- Provider auth fails: retry with different credentials.
- Provider unreachable: note in failed_providers.
- No assigned tickets: report and exit.

## Requirements

- **FR-001**: The workflow invokes three steps: resolve, aggregate, normalize. Rows: `US-UNIFIED-TICKET-FETCHER-R001`, `US-UNIFIED-TICKET-FETCHER-R001.1` to `.3`.
- **FR-002**: The workflow enforces raw_payloads has an entry per provider. Rows: `US-UNIFIED-TICKET-FETCHER-R002`.
- **FR-003**: The workflow enforces normalized schema and priority sort. Rows: `US-UNIFIED-TICKET-FETCHER-R003`.

## Success Criteria

- **SC-001**: The workflow resolves, aggregates, and normalizes. Rows: `US-UNIFIED-TICKET-FETCHER-R001.1` through `.3`.
- **SC-002**: raw_payloads has an entry per provider. Rows: `US-UNIFIED-TICKET-FETCHER-R002`.

## Assumptions

- unified-task-tracker is accessible for orchestrating multi-provider authentication.

## Why a new spec

No spec owns the unified-ticket-fetcher skill that aggregates assigned tickets from Jira, Plane, and ServiceNow.

## Scope and interfaces

In scope: the unified-ticket-fetcher skill and its three steps.

Out of scope: the individual providers, the unified-task-tracker, and the ticket data.
