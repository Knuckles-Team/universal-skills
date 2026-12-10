# US-UPTIME-SELF-HEALER — Detect down services in Uptime Kuma and automatically restore them

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/uptime-self-healer/`
Part: skills.library — Skill library
Depends-on: uptime-kuma-agent, container-manager-mcp, portainer-agent, tunnel-manager.
Code: `tests/test_uptime_self_healer.py`

## User Scanners & Testing

### User Story 1 - Query Uptime Kuma, auto-resolve down services, and deliver recovery report (Priority: P1)

An operator needs to query Uptime Kuma monitor lists for inactive/down status metrics, auto-resolve targeting strategies, and invoke container, stack, or host interventions to heal services.

**Acceptance Scanners**.

1. **Given** a set of monitors, ** When** the operator loads uptime-self-healer, ** Then** it reads all monitors (uptime_kuma_get_monitors, response lists each monitor and its status), isolates down monitors and asks the user to confirm healing (skill user-interaction, explicit confirmation recorded), inspects the container and event log (container_manager_mcp) and the stack (portainer-agent, failure cause identified), restarts (docker_restart_container or redeploy via portainer-agent, container reports running), polls uptime_kuma_get_heartbeats (latest heartbeat status is up), and delivers the recovery report (timeline from detection to recovery).

## User Scanners & Testing

### Requirements

- User confirmation required before healing.
- Container reports running after restart.
- Latest heartbeat status is up.

### Edge Cases

- Monitor not found: skip and note.
- Container restart fails: check logs and retry.
- Heartbeat not up: retry with different strategy.

## Requirements

- **FR-001**: The workflow invokes six steps: read monitors, isolate down, inspect, restart, poll, report. Rows: `US-UPTIME-SELF-HEALER-R001`, `US-UPTIME-SELF-HEALER-R001.1` to `.6`.
- **FR-002**: The workflow enforces user confirmation before healing. Rows: `US-UPTIME-SELF-HEALER-R002`.
- **FR-003**: The workflow enforces container reports running after restart. Rows: `US-UPTIME-SELF-HEALER-R003`.

## Success Criteria

- **SC-001**: The workflow reads monitors, isolates, inspects, restarts, polls, and reports. Rows: `US-UPTIME-SELF-HEALER-R001.1` through `.6`.
- **SC-002**: User confirmation is enforced before healing. Rows: `US-UPTIME-SELF-HEALER-R002`.

## Assumptions

- Uptime Kuma agent, container-manager-mcp, portainer-agent, and tunnel-manager are accessible.

## Why a new spec

No spec owns the uptime-self-healer skill that detects and heals down services in Uptime Kuma.

## Scope and interfaces

In scope: the uptime-self-healer skill and its six steps.

Out of scope: the individual monitors, the Uptime Kuma API, the container-manager-mcp, and the portainer-agent.
