---
name: payroll-processing
skill_type: workflow
description: 'Process a payroll cycle: compute pay and taxes, check compliance, and disburse payments.
  Use when running payroll or computing employee compensation and deductions.'
domain: ops-workflows
agent: finance_operations_coordinator
team_config:
  name: payroll_processing_team
  task_pattern: payroll computation and disbursement
  execution_mode: sequential
  specialist_ids:
    - accounting-agent
    - tax-calculator
    - compliance-checker
    - payment-processor
  tool_assignments:
    accounting-agent: [graph_query]
    tax-calculator: [data_science_mcp]
    compliance-checker: [graph_query]
    payment-processor: [graph_write]
concept: KG-2.12
metadata:
  spec_digest: '4bebc1ea29dbe28259f3fcda8be30c32db0ebefb7fe888590de9adb576088017'
  version: '1.7.0'
---

# Payroll Processing Workflow

**CONCEPT:KG-2.12 — Company Operations Domain**

Bi-weekly or monthly payroll processing with full US tax compliance.
Routes tax calculations to data-science-mcp for computation.

## Steps

1. Query payroll data via `graph_query`. Verify that employees, hours, PTO and deductions are returned.
2. Compute withholdings with `data_science_mcp`. Verify that federal, state, FICA and FUTA/SUTA figures exist for each employee.
3. Validate FLSA rules with `graph_query`. Verify that the compliance result flags no violations.
4. Execute payroll with `graph_write` after human sign-off. Verify that paystubs and `PayrollRecord` nodes exist.
5. Report with the `arbora` agent. Verify that KPIs are updated.

### Step 0: Query Payroll Data
**Agent**: `accounting-agent`
**Tools**: `graph_query`

Query the ERP system (via abstracted adapter) for:
- Active employees and their compensation bands
- Hours worked (for non-exempt employees)
- PTO usage
- Bonus/commission accruals
- Pre-tax deductions (401k, HSA, FSA)

### Step 1: Compute Tax Withholdings
**Agent**: `tax-calculator`
**Tools**: `data_science_mcp`

Route to data-science-mcp on heavy hardware for computation:
- Federal income tax (per W-4 configuration)
- State income tax (per state withholding form)
- FICA (Social Security: 6.2% up to wage base + Medicare: 1.45%)
- Additional Medicare tax (0.9% above $200K)
- FUTA/SUTA (employer-side)

### Step 2: FLSA Compliance Validation
**Agent**: `compliance-checker`
**Tools**: `graph_query`

Validate against US employment law:
- Minimum wage compliance (federal $7.25 + state minimums)
- Overtime calculation for non-exempt (1.5x for >40 hrs/week)
- Tip credit calculations (if applicable)
- Youth wage compliance
- Garnishment limits (Title III CCPA)

### Step 3: Execute Payroll
**Agent**: `payment-processor`
**Tools**: `graph_write`

Execute via ERP adapter:
- Generate paystubs
- Initiate direct deposits
- Create PayrollRecord nodes in KG for each employee
- Log tax liability accruals
- Generate payroll journal entries

### Step 4: Post-Payroll Reporting
**Agent**: `arbora`

KG persistence:
- PayrollRecord nodes with full tax breakdown
- Link to Employee, PayPeriod, and CompensationBand
- Update KPIs: total payroll expense, effective tax rate, benefits cost ratio

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Missing hours | ERP gap | Correct the hours in the ERP source and re-run `graph_query` before computing withholdings |
| Compliance violation | Below minimum wage | Raise pay to the legal minimum in the ERP and re-run the FLSA validation |
| No sign-off | Authority missing | Stop before Step 3 and obtain signing authority before executing payroll |

## Output
- PayrollRecord nodes in KG for all employees
- Paystubs generated
- Direct deposits initiated
- Tax liability journal entries created
- Compliance validation report

## Human Oversight Required
✅ Financial signing authority required for payroll disbursement.

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — Query Payroll Data; Step 1 — Compute Tax Withholdings; Step 2 — FLSA Compliance Validation; Step 3 — Execute Payroll; Step 4 — Post-Payroll Reporting

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

Bi-weekly/monthly payroll processing with US tax compliance

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_query`
- `graph_orchestrate`
- `graph_write`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
