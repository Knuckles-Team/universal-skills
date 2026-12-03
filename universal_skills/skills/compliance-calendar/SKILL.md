---
name: compliance-calendar
description: >-
  Keep obligations with recurrence, an owner and a due date; raise reminders;
  attach evidence when complete; and list overdue obligations. Use when managing
  compliance obligations or checking overdue items.
license: MIT
metadata:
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

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`legal-peripherals-entity-compliance-tracker`, `legal-peripherals-compliance-watch`,
`paperless-ngx-document-management`

## Gate

Marking an obligation complete waits for the **publish** gate. The skill verifies
that evidence is present before proceeding.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

## Steps

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

1. Read the obligations from the profile. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"names": [...], "recurrence":
   {...}}}`. Verify that the response returns each obligation with its current
   status.
2. Check upcoming due dates. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"obligation_id": "<id>",
   "period": "<period>"}}`. For each obligation with a due date within the next
   period, verify that a reminder has been raised and the owner field is
   populated.
3. Review completed obligations. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"obligation_id": "<id>"}}`.
   For each marked complete, verify that evidence has been attached.
   Flag obligations without evidence as incomplete.
4. List overdue obligations. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period": "<period>"}}`.
   Collect each overdue obligation with its age and owner. Verify that all
   overdue items are reported.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Obligation not found in tracker | Name mismatch | Report the missing obligation and stop with `waiting` state. |
| Evidence not attached | Proof not yet provided | Flag the obligation as incomplete and continue to the next. |
| Compliance watch times out | Slow response | Retry once; if failing, list overdue items from tracker only. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
