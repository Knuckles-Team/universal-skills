# US-EMPLOYEE-ONBOARDING — Full employee onboarding pipeline (I-9, W-4, payroll, benefits, provisioning)

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/employee-onboarding/`
Part: skills.library — Skill library
Depends-on: hr-coordinator, document-generator, payroll-agent, benefits-agent, systems-provisioner (specialist agents with tools).
Code: `tests/test_employee_onboarding.py`

## User Scenarios & Testing

### User Story 1 - Onboard a new employee with US employment law compliance (Priority: P1)

An HR operations coordinator needs to perform full employee onboarding compliant with US employment law: generate onboarding documents, set up payroll and benefits, and provision systems access.

**Acceptance Scenarios**.

1. **Given** a new hire, **When** the coordinator loads employee-onboarding, **Then** it collects new hire details (hr_coordinator, name/position/department/start date/salary/FLSA classification recorded), generates employment documents (document_generator, document_tools, offer letter/I-9/W-4/state withholding form exist), configures payroll (payroll_agent, graph_query/graph_write, PayrollRecord node returned by graph_query), enrolls benefits (benefits_agent, graph_write, BenefitsPlan enrollment edges exist for employee), registers in the KG (arbora_agent, W2Employee node links to I9Verification and W4Form nodes), and provisions accounts (systems_provisioner, systems_manager, email and Git accounts confirmed active).

## Edge Cases

- HR data incomplete: ask user for missing fields.
- Document generation fails: retry with different format.
- Payroll config fails: check payroll system and retry.

## Requirements

- **FR-001**: The workflow invokes six steps across five specialist agents. Rows: `US-EMPLOYEE-ONBOARDING-R001`, `US-EMPLOYEE-ONBOARDING-R001.1` to `.6`.
- **FR-002**: The workflow enforces US employment law compliance (I-9, W-4, FLSA). Rows: `US-EMPLOYEE-ONBOARDING-R002`.
- **FR-003**: The workflow provisions systems access. Rows: `US-EMPLOYEE-ONBOARDING-R003`.

## Success Criteria

- **SC-001**: The workflow collects, generates, configures payroll, enrolls benefits, registers in KG, and provisions. Rows: `US-EMPLOYEE-ONBOARDING-R001.1` through `.6`.
- **SC-002**: I-9, W-4, and FLSA compliance are confirmed. Rows: `US-EMPLOYEE-ONBOARDING-R002`.

## Assumptions

- The hr_operations_coordinator agent is available.
- document_tools, graph_query, graph_write, systems_manager are accessible.

## Why a new spec

No spec owns the employee-onboarding workflow that performs full employee onboarding.

## Scope and interfaces

In scope: the employee-onboarding workflow skill and its six steps across five specialist agents.

Out of scope: the individual employee data, the payroll system, the benefits system, and the graph database.
