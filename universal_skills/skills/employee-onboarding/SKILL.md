---
name: employee-onboarding
description: 'Onboard a new employee: generate onboarding documents, set up payroll and benefits,
  and provision systems access. Use when onboarding or provisioning a new hire.'
metadata:
  version: '1.9.0'
  spec_digest: '7b72a436eccfc0fc41002547eb7b9fbd9c7df5967957c3493290ae0dfe7c7e13'
  version: '1.9.0'
  skill_type: workflow
  domain: ops-workflows
  agent: hr_operations_coordinator
  team_config:
    name: hr_onboarding_team
    task_pattern: employee onboarding and provisioning
    execution_mode: sequential
    specialist_ids:
      - hr-coordinator
      - document-generator
      - payroll-agent
      - benefits-agent
      - systems-provisioner
    tool_assignments:
      hr-coordinator: [graph_query, graph_write]
      document-generator: [document_tools]
      payroll-agent: [graph_query, graph_write]
      benefits-agent: [graph_query, graph_write]
      systems-provisioner: [systems_manager]
  concept: KG-2.12
---

# Employee Onboarding Workflow

**CONCEPT:KG-2.12 — Company Operations Domain**

Full employee onboarding pipeline compliant with US employment law.
Handles I-9, W-4, payroll setup, benefits enrollment, and account provisioning.

<!-- spec:begin -->
## Goal

Onboard a new employee: generate onboarding documents, set up payroll and benefits, and provision systems access.

## Steps

1. Collect the new hire details with the `hr-coordinator` agent.
   - Run: `hr-coordinator`
   - Verify: Name, position, department, start date, salary and FLSA classification are all recorded.
2. Generate the employment documents with the `document-generator` agent using `document_tools`.
   - Run: `document-generator`
   - Verify: The offer letter, I-9, W-4 and state withholding form exist.
3. Configure payroll with the `payroll-agent` using `graph_query` and `graph_write`.
   - Run: `payroll-agent`
   - Verify: A `PayrollRecord` node is returned by `graph_query`.
4. Enroll benefits with the `benefits-agent` using `graph_write`.
   - Run: `benefits-agent`
   - Verify: `BenefitsPlan` enrollment edges exist for the employee.
5. Register the employee in the Knowledge Graph with the `arbora` agent.
   - Run: `arbora`
   - Verify: The `W2Employee` node links to the `I9Verification` and `W4Form` nodes.
6. Provision accounts with the `systems-provisioner` using `systems_manager`.
   - Run: `systems-provisioner`
   - Verify: The email and Git accounts are confirmed active.

## Outputs

- The email and Git accounts are confirmed active.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Name, position, department, start date, salary and FLSA classification are all recorded | Stop, read the output of `hr-coordinator`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The offer letter, I-9, W-4 and state withholding form exist | Stop, read the output of `document-generator`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: A `PayrollRecord` node is returned by `graph_query` | Re-run `graph_write` for `PayrollRecord` after confirming ERP connectivity. |
| Step 4 fails | The check did not hold: `BenefitsPlan` enrollment edges exist for the employee | Stop, read the output of `benefits-agent`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: The `W2Employee` node links to the `I9Verification` and `W4Form` nodes | Stop, read the output of `arbora`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: The email and Git accounts are confirmed active | Check the error from `systems_manager` and have an admin grant access, then provision the failed account only. |
<!-- spec:end -->

### Step 0: Gather New Hire Information
**Agent**: `hr-coordinator`

Collect employee details: name, SSN, address, position, department,
start date, salary, FLSA classification (exempt/non-exempt).

### Step 1: Generate Employment Documents
**Agent**: `document-generator`
**Tools**: `document_tools`

Generate the following documents:
- Offer letter
- I-9 (Employment Eligibility Verification)
- W-4 (Employee's Withholding Certificate)
- State withholding form (based on work state)
- Employee handbook acknowledgment
- At-will employment agreement (if applicable)

### Step 2: Payroll Setup
**Agent**: `payroll-agent`
**Tools**: `graph_query`, `graph_write`

Configure payroll in the ERP system (ERPNext/Akaunting/Odoo via adapter):
- Set up direct deposit
- Configure federal withholding per W-4
- Configure state withholding
- Set FICA/Medicare deductions
- Create PayrollRecord node in KG

### Step 3: Benefits Enrollment
**Agent**: `benefits-agent`
**Tools**: `graph_query`, `graph_write`

Enroll employee in eligible benefits plans:
- Medical/Dental/Vision (within 30-day enrollment window)
- 401(k) enrollment
- Life insurance
- Disability coverage
- Create BenefitsPlan enrollment edges in KG

### Step 4: KG Registration
**Agent**: `arbora`

Create KG nodes:
- W2Employee (or Contractor1099) node
- PositionRole node
- Department assignment edge
- I9Verification node
- W4Form node
- FLSAClassification node
- Manager reportsTo edge

### Step 5: Systems Provisioning
**Agent**: `systems-provisioner`
**Tools**: `systems_manager`

Provision employee accounts:
- Email account
- Git/GitLab access
- Communication tools (Slack/Matrix/etc.)
- Project management (Plane) access
- VPN/SSH access (if applicable)

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| I-9 not completed in 3 business days | Documents not collected from the hire | Escalate to the `hr-coordinator` agent and complete the I-9 per the US Compliance Checklist. |
| Payroll node missing | ERP adapter write failed | Re-run `graph_write` for `PayrollRecord` after confirming ERP connectivity. |
| Account provisioning fails | Systems manager lacks permission | Check the error from `systems_manager` and have an admin grant access, then provision the failed account only. |

## US Compliance Checklist
- [ ] I-9 completed within 3 business days of hire
- [ ] W-4 configured before first payroll
- [ ] State withholding configured
- [ ] FLSA classification documented
- [ ] Benefits enrollment offered within 30 days
- [ ] Workers' compensation coverage verified
- [ ] EEO-1 category assigned

## Output
- Employee node in KG with all compliance documents linked
- Payroll configured in ERP
- Benefits enrollment confirmed
- All accounts provisioned

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Gather New Hire Information; Step 1 — Generate Employment Documents; Step 2 — Payroll Setup; Step 3 — Benefits Enrollment; Step 4 — KG Registration; Step 5 — Systems Provisioning

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
