# US-PAYROLL-PROCESSING — Bi-weekly/monthly payroll processing with US tax compliance

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `OPS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/payroll-processing/`
Part: skills.library — Skill library
Depends-on: accounting-agent, tax-calculator, compliance-checker, payment-processor (specialist agents with tools).
Code: `tests/test_payroll_processing.py`

## User Scenarios & Testing

### User Story 1 - Process payroll with full US tax compliance (Priority: P1)

A finance operations coordinator needs bi-weekly or monthly payroll processing with full US tax compliance: compute pay and taxes, check compliance, and disburse payments. Tax calculations are routed to data-science-mcp.

**Acceptance Scenarios**.

1. **Given** a payroll period, **When** the coordinator loads payroll-processing, **Then** it queries payroll data (accounting_agent, graph_query, returns employees/hours/PTO/deductions), computes withholdings (tax_calculator, data_science_mcp, returns federal/state/FICA/FUTA/SUTA figures for each employee), validates FLSA rules (compliance_checker, graph_query, flags no violations), executes payroll (payment_processor, graph_write, paystubs and PayrollRecord nodes exist after human sign-off), and reports (arbora_agent, KPIs updated).

## Edge Cases

- Payroll data missing: ask user for missing fields.
- Tax calculation fails: retry with different parameters.
- Compliance check fails: list non-compliant employees.

## Requirements

- **FR-001**: The workflow invokes five steps across four specialist agents. Rows: `US-PAYROLL-PROCESSING-R001`, `US-PAYROLL-PROCESSING-R001.1` to `.5`.
- **FR-002**: The workflow enforces human sign-off before payroll execution. Rows: `US-PAYROLL-PROCESSING-R002`.
- **FR-003**: The workflow enforces FLSA compliance. Rows: `US-PAYROLL-PROCESSING-R003`.

## Success Criteria

- **SC-001**: The workflow queries, computes, validates, executes, and reports. Rows: `US-PAYROLL-PROCESSING-R001.1` through `.5`.
- **SC-002**: Human sign-off is obtained before execution. Rows: `US-PAYROLL-PROCESSING-R002`.

## Assumptions

- The finance_operations_coordinator agent is available.
- data_science_mcp, graph_query, graph_write are accessible.

## Why a new spec

No spec owns the payroll-processing workflow that processes payroll with US tax compliance.

## Scope and interfaces

In scope: the payroll-processing workflow skill and its five steps across four specialist agents.

Out of scope: the individual employee records, the tax calculation engine, and the graph database.
