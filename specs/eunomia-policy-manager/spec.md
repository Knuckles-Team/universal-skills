# US-EUNOMIA-POLICY-MANAGER — Manage Eunomia authorization policies for MCP fleet

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/eunomia-policy-manager/`
Part: skills.library — Skill library
Depends-on: Eunomia Server, eunomia-sdk, policy JSON files.
Code: `tests/test_eunomia_policy_manager.py`

## User Scenarios & Testing

### User Story 1 - List, create, push, and delete Eunomia policies (Priority: P1)

An operator needs to manage Eunomia authorization policies for the MCP server fleet: list all policies, create new ones, push them to the centralized server, and delete existing ones. The workflow connects to the Eunomia server at EUNOMIA_ENDPOINT, manages policies in POLICY_DIR, and never commits secrets.

**Acceptance Scenarios**.

1. **Given** a policy management task, **When** the operator loads eunomia-policy-manager, **Then** it lists policies (list_policies.py, connects to EUNOMIA_ENDPOINT, returns all registered policies with name/description/effect/rules), creates policies (policy JSON files in services/eunomia/policies/), pushes policies to server (policy push), or deletes policies (policy delete).

### User Story 2 - Enforce no committed secrets (Priority: P1)

The workflow must never commit EUNOMIA_ENDPOINT or policy credentials.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the Configuration section, **Then** it finds the explicit "Resolve through AgentConfig" and "never commit it" requirements for EUNOMIA_ENDPOINT.

## Edge Cases

- Eunomia server unreachable: retry with different endpoint or check network.
- Policy JSON invalid: fix syntax and retry.
- Policy already exists: update or skip.

## Requirements

- **FR-001**: The workflow supports four operations: list, create, push, delete. Rows: `US-EUNOMIA-POLICY-MANAGER-R001`, `US-EUNOMIA-POLICY-MANAGER-R001.1` to `.4`.
- **FR-002**: The workflow enforces no committed secrets. Rows: `US-EUNOMIA-POLICY-MANAGER-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-EUNOMIA-POLICY-MANAGER-R003`.

## Success Criteria

- **SC-001**: The workflow supports list, create, push, and delete operations. Rows: `US-EUNOMIA-POLICY-MANAGER-R001.1` through `.4`.
- **SC-002**: EUNOMIA_ENDPOINT is never committed. Rows: `US-EUNOMIA-POLICY-MANAGER-R002`.

## Assumptions

- Eunomia Server is accessible at EUNOMIA_ENDPOINT (resolved from AgentConfig).
- eunomia-sdk is installed (pip install eunomia-sdk).
- Policy JSON files exist in services/eunomia/policies/.

## Why a new spec

No spec owns the eunomia-policy-manager skill that manages Eunomia authorization policies for the MCP fleet.

## Scope and interfaces

In scope: the eunomia-policy-manager skill and its four operations.

Out of scope: the individual Eunomia policies, the policy JSON files, and the Eunomia server.
