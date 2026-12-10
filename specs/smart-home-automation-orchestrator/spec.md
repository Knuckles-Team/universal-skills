# US-SMART-HOME-AUTOMATION — Interact with Home Assistant for device state and automation

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/smart-home-automation-orchestrator/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent (specialist agents with tools).
Code: `tests/test_smart_home_automation.py`

## User Scenarios & Testing

### User Story 1 - Read device states, query calendar, trigger scenes (Priority: P1)

An infrastructure operator needs to interact with Home Assistant: read device states, query calendar schedules, and trigger specific smart home services, scenes, scripts, or events.

**Acceptance Scenarios**.

1. **Given** a smart home environment, **When** the operator loads smart-home-automation-orchestrator, **Then** it reads device states and calendar events (home_assistant_states list_states, home_assistant_calendar get_calendar_events), triggers the scene or service (home_assistant_services call_service), re-reads affected entities, and persists with graph_write as typed nodes and edges.

### User Story 2 - Enforce verification after automation (Priority: P1)

After triggering a scene or service, the workflow must re-read the affected entity and verify that its state matches the intended scene.

**Acceptance Scenarios**.

1. **Given** an automation trigger, **When** the workflow reaches Step 2, **Then** it re-reads the affected entity and verifies the state matches the intended scene.

## Edge Cases

- Home Assistant unreachable: retry once and report.
- Service call fails: check service name and parameters.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes four steps across two specialist agents. Rows: `US-SMART-HOME-AUTOMATION-R001`, `US-SMART-HOME-AUTOMATION-R001.1` to `.4`.
- **FR-002**: The workflow enforces post-automation verification. Rows: `US-SMART-HOME-AUTOMATION-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-SMART-HOME-AUTOMATION-R003`.

## Success Criteria

- **SC-001**: The workflow reads states, triggers, verifies, and persists. Rows: `US-SMART-HOME-AUTOMATION-R001.1` through `.4`.
- **SC-002**: Post-automation state matches the intended scene. Rows: `US-SMART-HOME-AUTOMATION-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- home-assistant-agent is accessible.
- The arbora graph_orchestrate interface is available.

## Why a new spec

No spec owns the smart-home-automation-orchestrator workflow that interacts with Home Assistant.

## Scope and interfaces

In scope: the smart-home-automation-orchestrator workflow skill and its four steps across two specialist agents.

Out of scope: the Home Assistant API, the home-assistant-agent, and the graph database.
