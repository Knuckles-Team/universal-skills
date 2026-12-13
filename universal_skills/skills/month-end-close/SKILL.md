---
name: month-end-close
description: >-
  Match processor payouts and fees to ledger entries for one period, list
  unmatched items, and prepare the closing checklist without posting. Use when
  preparing a period-end close or reconciliation.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'a12414b62a5e5693799bc6c38affc2638ac513325ce721a9805098d7fb4f01b3'
  version: '1.9.0'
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

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`erpnext-accounting`, `firefly-iii-transaction-ledger`

## Gate

Posting a closing entry waits for the **money** gate. The skill lists unmatched
items and prepares the checklist but never posts.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Match processor payouts and fees to ledger entries for one period, list unmatched items, and prepare the closing checklist without posting.

## Steps

1. Read the period from the profile. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"start": "<date>", "end": "<date>"}}`.
   - Run: `act`
   - Verify: Verify that the response returns all transactions for the period.
2. Read the processor payouts for the same period. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period_start": "<start>", "period_end": "<end>"}}`.
   - Run: `act`
   - Verify: Verify that the payout count matches the processor record count.
3. Match payouts to ledger entries. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"payouts": [...], "ledger": [...]}}`.
   - Run: `act`
   - Verify: Verify that each matched pair is valid and record any unmatched items with amount and period.
4. Read the processor fees for the period. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period_start": "<start>", "period_end": "<end>"}}`. Compare each fee to its ledger entry.
   - Run: `act`
   - Verify: Verify each match and list unmatched fees with amount and reference.
5. Prepare the closing checklist. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"unmatched_items": [...], "period_summary": {...}, "discrepancies": [...]}}`.
   - Run: `act`
   - Verify: Verify that the checklist contains all three sections. Do not post any closing entry.

## Outputs

- Verify that the checklist contains all three sections. Do not post any closing entry.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the response returns all transactions for the period | Retry once; if still failing, report and stop. |
| Step 2 fails | The check did not hold: Verify that the payout count matches the processor record count | Retry once; if still failing, report and stop. |
| Step 3 fails | The check did not hold: Verify that each matched pair is valid and record any unmatched items with amount and period | Retry once; if still failing, report and stop. |
| Step 4 fails | The check did not hold: Verify each match and list unmatched fees with amount and reference | Retry once; if still failing, report and stop. |
| Step 5 fails | The check did not hold: Verify that the checklist contains all three sections. Do not post any closing entry | Report the denial and end with `blocked` state. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Period not found in ledger | Period data not yet loaded | Report the period as missing and stop with `waiting` state. |
| Mismatch exceeds threshold | Amount difference above tolerance | Queue the discrepancy for manual review and stop. |
| Ledger read times out | Large period or slow response | Retry once; if still failing, report and stop. |
| Money gate denied | Closing entry blocked | Report the denial and end with `blocked` state. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
