---
name: sales-tax-preparation
description: >-
  Compute taxable sales per period and jurisdiction from the ERP, prepare the
  return worksheet, and stop before filing or paying. Use when preparing a tax
  return or calculating taxable sales.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '7c0a81885b9492ff849035b679bfb82b33ad33ddc81fa91dc3c0798929e44217'
  version: '1.9.0'
  domain: business-roles
  skill_type: skill
  tags: [finance, tax, compliance, filing]
---

# Sales Tax Preparation

Computes taxable sales and prepares the return worksheet without filing.

## Profile inputs

The skill reads from the business profile: `state`, `filing_period` (monthly,
quarterly, or annual), `erp_system`, `legal_filing_gate` (bool).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`erpnext-accounting`, `legal-peripherals-entity-compliance-tracker`

## Gate

Filing and payment wait for the **legal filing** gate. The skill stops before
either action.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Compute taxable sales per period and jurisdiction from the ERP, prepare the return worksheet, and stop before filing or paying.

## Steps

1. Read the filing period from the profile. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"state": "<state>", "start": "<start>", "end": "<end>"}}`.
   - Run: `act`
   - Verify: Verify that the response returns the taxable base per jurisdiction.
2. Compute the tax per jurisdiction. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"state": "<state>", "taxable_base": {...}}}`. Apply the correct rate for the profile's state. Sum taxable sales by jurisdiction.
   - Run: `act`
   - Verify: Verify that the total taxable base matches the ERP summary.
3. Prepare the return worksheet. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"base": {...}, "rate": "<rate>", "period": "<period>"}}`. Collect the taxable base, computed tax, source documents and the filing period.
   - Run: `act`
   - Verify: Verify that the worksheet contains all required fields.
4. Stop before filing or paying. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"worksheet_id": "<id>"}}`. Do not submit the return or make any payment. Report the worksheet and the filing gate as pending.
   - Run: `act`
   - Verify: Verify the state is pending and no filing action was taken.

## Outputs

- Verify the state is pending and no filing action was taken.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the response returns the taxable base per jurisdiction | Report and stop with `waiting` state. |
| Step 2 fails | The check did not hold: Verify that the total taxable base matches the ERP summary | Report and stop with `waiting` state. |
| Step 3 fails | The check did not hold: Verify that the worksheet contains all required fields | Review the source data and retry the computation. |
| Step 4 fails | The check did not hold: Verify the state is pending and no filing action was taken | Stop, read the output of `act`, fix the input it names and run the step again. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Tax rate not found for state | Profile missing state rate | Report and stop with `waiting` state. |
| ERP data missing for period | Period not yet closed in ERP | Report and stop with `waiting` state. |
| Worksheet validation fails | Missing required field | Review the source data and retry the computation. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
