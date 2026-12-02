---
name: owner-weekly-digest
description: >-
  Gather pending approvals, KPIs, overdue obligations and open incidents for
  one week and write a digest in the profile language. Use when generating a
  weekly owner digest.
license: MIT
metadata:
  spec_digest: '560e0d2c21ae5120d841086f6395c66d426216f0fbafe8e37631ccdf4060f6d4'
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

## Composes

`lgtm-grafana-dashboards`, `plane-my-priority-queue`,
`mattermost-channel-messaging`

## Gate

Posting outside the owner channel waits for the **publish** gate.

## Steps

1. Gather pending approvals. Call `act` with
   `op="queue.read_pending"` and `params={"period_start": "<start>",
   "period_end": "<end>"}`. Collect all items pending approval with their
   priority and age. Verify that each item has a priority field.
2. Read KPIs. Call `act` with
   `op="dashboards.read_kpis"` and `params={"owner_id": "<id>",
   "period": "<period>"}`. Collect each KPI with its current value and
   period-over-period change. Verify that each KPI has a value and a
   change indicator.
3. List overdue obligations. Call `act` with
   `op="compliance.read_overdue"` and `params={"period_start": "<start>",
   "period_end": "<end>"}`. Collect each with its due date, owner and age.
   Verify that all overdue items are included.
4. List open incidents. Call `act` with
   `op="alerts.read_open"` and `params={"period_start": "<start>",
   "period_end": "<end>"}`. Collect each with its severity, status and
   duration. Verify that each incident has a severity and status.
5. Write the digest. Call `act` with
   `op="messaging.compose_digest"` and `params={"period": "<period>",
   "approvals": [...], "kpis": [...], "obligations": [...], "incidents": [...]}`.
   Compose the weekly digest in the profile language with the four sections.
   Verify that the digest has all four sections.
6. Post the digest. Call `act` with
   `op="messaging.post"` and `params={"channel": "owner", "content": "<content>"}`.
   If posting outside the owner channel, request the publish gate and wait
   for a grant. Verify the post succeeded.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Dashboard data unavailable | Grafana offline | Report the missing KPIs and continue with available data. |
| Queue read fails | Priority queue error | Report the queue section as missing and continue. |
| Channel not found | Invalid channel id | Report and stop with `waiting` state. |
| Publish gate denied | Gate request rejected | Queue the digest for manual posting and report `blocked`. |

<!-- spec:begin -->
## Goal

Gather pending approvals, KPIs, overdue obligations, and open incidents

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
