---
name: compliance-calendar
description: >-
  Keep obligations with recurrence, an owner and a due date; raise reminders;
  attach evidence when complete; and list overdue obligations. Use when managing
  compliance obligations or checking overdue items.
license: MIT
metadata:
  spec_digest: '99353b75b317320c7fcea6c8d1f0d7e80d1a148691ea97439205167991109224'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [compliance, calendar, obligations, tracking]
---

# Compliance Calendar Keeper

Keeps obligations with recurrence rules, raises reminders, and lists overdue items.

## Profile inputs

The skill reads from the business profile: `obligations` (list of obligation
names with recurrence and due date rules), `owner` (primary responsible person).

## Composes

`legal-peripherals-entity-compliance-tracker`, `legal-peripherals-compliance-watch`,
`paperless-ngx-document-management`

## Gate

Marking an obligation complete waits for the **publish** gate. The skill verifies
that evidence is present before proceeding.

## Steps

1. Read the obligations from the profile. Call `act` with
   `op="compliance.tracker_read"` and `params={"names": [...], "recurrence":
   {...}}`. Verify that the response returns each obligation with its current
   status.
2. Check upcoming due dates. Call `act` with
   `op="compliance.check_due"` and `params={"obligation_id": "<id>",
   "period": "<period>"}`. For each obligation with a due date within the next
   period, verify that a reminder has been raised and the owner field is
   populated.
3. Review completed obligations. Call `act` with
   `op="compliance.get_completed"` and `params={"obligation_id": "<id>"}`.
   For each marked complete, verify that evidence has been attached.
   Flag obligations without evidence as incomplete.
4. List overdue obligations. Call `act` with
   `op="compliance.overdue_list"` and `params={"period": "<period>"}`.
   Collect each overdue obligation with its age and owner. Verify that all
   overdue items are reported.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Obligation not found in tracker | Name mismatch | Report the missing obligation and stop with `waiting` state. |
| Evidence not attached | Proof not yet provided | Flag the obligation as incomplete and continue to the next. |
| Compliance watch times out | Slow response | Retry once; if failing, list overdue items from tracker only. |

<!-- spec:begin -->
## Goal

Track compliance obligations with recurrence, reminders, and evidence

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
