---
name: sales-tax-preparation
description: >-
  Compute taxable sales per period and jurisdiction from the ERP, prepare the
  return worksheet, and stop before filing or paying. Use when preparing a tax
  return or calculating taxable sales.
license: MIT
metadata:
  spec_digest: 'aba3839fa417f8ce184d87884e72809bc2c05308d0c5dfd22cba1e111f07b923'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [finance, tax, compliance, filing]
---

# Sales Tax Preparation

Computes taxable sales and prepares the return worksheet without filing.

## Profile inputs

The skill reads from the business profile: `state`, `filing_period` (monthly,
quarterly, or annual), `erp_system`, `legal_filing_gate` (bool).

## Composes

`erpnext-accounting`, `legal-peripherals-entity-compliance-tracker`

## Gate

Filing and payment wait for the **legal filing** gate. The skill stops before
either action.

## Steps

1. Read the filing period from the profile. Call `act` with
   `op="erp.read_taxable_sales"` and `params={"state": "<state>", "start":
   "<start>", "end": "<end>"}`. Verify that the response returns the taxable
   base per jurisdiction.
2. Compute the tax per jurisdiction. Call `act` with
   `op="tax.compute_per_jurisdiction"` and `params={"state": "<state>",
   "taxable_base": {...}}`. Apply the correct rate for the profile's
   state. Sum taxable sales by jurisdiction. Verify that the total taxable base
   matches the ERP summary.
3. Prepare the return worksheet. Call `act` with
   `op="tax.prepare_worksheet"` and `params={"base": {...}, "rate": "<rate>",
   "period": "<period>"}`. Collect the taxable base, computed tax, source
   documents and the filing period. Verify that the worksheet contains all
   required fields.
4. Stop before filing or paying. Call `act` with
   `op="tax.check_filing_status"` and `params={"worksheet_id": "<id>"}`. Do not
   submit the return or make any payment. Report the worksheet and the filing
   gate as pending. Verify the state is pending and no filing action was taken.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Tax rate not found for state | Profile missing state rate | Report and stop with `waiting` state. |
| ERP data missing for period | Period not yet closed in ERP | Report and stop with `waiting` state. |
| Worksheet validation fails | Missing required field | Review the source data and retry the computation. |

<!-- spec:begin -->
## Goal

Compute taxable sales and prepare return worksheets without filing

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
- none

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
