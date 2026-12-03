---
name: owner-weekly-digest
description: >-
  Gather pending approvals, KPIs, overdue obligations and open incidents for
  one week and write a digest in the profile language. Use when generating a
  weekly owner digest.
license: MIT
metadata:
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [digest, reporting, kpi, weekly]
---

# Owner Weekly Digest

Gathers pending approvals, KPIs, overdue obligations and open incidents.

## Profile inputs

The skill reads from the business profile: `period` (week start/end),
`publish_gate` (bool — whether posting outside the owner channel needs the
publish gate).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`lgtm-grafana-dashboards`, `plane-my-priority-queue`,
`mattermost-channel-messaging`

## Gate

Posting outside the owner channel waits for the **publish** gate.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

## Steps

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

1. Gather pending approvals. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period_start": "<start>",
   "period_end": "<end>"}}`. Collect all items pending approval with their
   priority and age. Verify that each item has a priority field.
2. Read KPIs. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"owner_id": "<id>",
   "period": "<period>"}}`. Collect each KPI with its current value and
   period-over-period change. Verify that each KPI has a value and a
   change indicator.
3. List overdue obligations. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period_start": "<start>",
   "period_end": "<end>"}}`. Collect each with its due date, owner and age.
   Verify that all overdue items are included.
4. List open incidents. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period_start": "<start>",
   "period_end": "<end>"}}`. Collect each with its severity, status and
   duration. Verify that each incident has a severity and status.
5. Write the digest. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period": "<period>",
   "approvals": [...], "kpis": [...], "obligations": [...], "incidents": [...]}}`.
   Compose the weekly digest in the profile language with the four sections.
   Verify that the digest has all four sections.
6. Post the digest. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"channel": "owner", "content": "<content>"}}`.
   If posting outside the owner channel, request the publish gate and wait
   for a grant. Verify the post succeeded.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Dashboard data unavailable | Grafana offline | Report the missing KPIs and continue with available data. |
| Queue read fails | Priority queue error | Report the queue section as missing and continue. |
| Channel not found | Invalid channel id | Report and stop with `waiting` state. |
| Publish gate denied | Gate request rejected | Queue the digest for manual posting and report `blocked`. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
