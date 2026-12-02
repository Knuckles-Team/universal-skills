---
name: month-end-close
description: >-
  Match processor payouts and fees to ledger entries for one period, list
  unmatched items, and prepare the closing checklist without posting. Use when
  preparing a period-end close or reconciliation.
license: MIT
metadata:
  spec_digest: '43f8177cc70525848a16c425139b76bd61b3847b5dffdf9935baa004b7152fbe'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [finance, month-end-close, reconciliation, ledger]
---

# Month-End Close and Reconciliation

Matches payouts and fees to ledger entries and prepares the closing checklist.

## Profile inputs

The skill reads from the business profile: `period` (date range), `erp_system`,
`ledger_system`, `money_gate` (bool — whether posting a closing entry needs the
money gate).

## Composes

`erpnext-accounting`, `firefly-iii-transaction-ledger`

## Gate

Posting a closing entry waits for the **money** gate. The skill lists unmatched
items and prepares the checklist but never posts.

## Steps

1. Read the period from the profile. Call `act` with
   `op="ledger.read"` and `params={"start": "<date>", "end": "<date>"}`.
   Verify that the response returns all transactions for the period.
2. Read the processor payouts for the same period. Call `act` with
   `op="erp.read_payouts"` and `params={"period_start": "<start>",
   "period_end": "<end>"}`. Verify that the payout count matches the processor
   record count.
3. Match payouts to ledger entries. Call `act` with
   `op="erp.match_payouts"` and `params={"payouts": [...], "ledger": [...]}`.
   Verify that each matched pair is valid and record any unmatched items with
   amount and period.
4. Read the processor fees for the period. Call `act` with
   `op="erp.read_fees"` and `params={"period_start": "<start>",
   "period_end": "<end>"}`. Compare each fee to its ledger entry. Verify each
   match and list unmatched fees with amount and reference.
5. Prepare the closing checklist. Call `act` with
   `op="ledger.prepare_checklist"` and `params={"unmatched_items": [...],
   "period_summary": {...}, "discrepancies": [...]}`. Verify that the
   checklist contains all three sections. Do not post any closing entry.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Period not found in ledger | Period data not yet loaded | Report the period as missing and stop with `waiting` state. |
| Mismatch exceeds threshold | Amount difference above tolerance | Queue the discrepancy for manual review and stop. |
| Ledger read times out | Large period or slow response | Retry once; if still failing, report and stop. |
| Money gate denied | Closing entry blocked | Report the denial and end with `blocked` state. |

<!-- spec:begin -->
## Goal

Month-End Close and Reconciliation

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
