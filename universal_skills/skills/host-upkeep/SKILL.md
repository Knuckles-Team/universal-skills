---
name: host-upkeep
description: >-
  Track patch cadence, backup verification, restore tests, certificate and
  domain expiry, and uptime incidents; triage from monitor and log evidence;
  list lapsed duties. Use when checking host health or triaging an incident.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'e5b39ddc50285827b547c5be9fd388750e7bcb740272559cd2afcd692be9c754'
  version: '1.9.0'
  domain: business-roles
  skill_type: skill
  tags: [infrastructure, host, upkeep, incidents]
---

# Host Keep-the-Lights-On

Tracks patch cadence, backups, certificates and incidents.

## Profile inputs

The skill reads from the business profile: `hosts` (list of host ids),
`patch_cadence` (days between patches), `production_gate` (bool).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`tunnel-manager-remote-execution`, `tunnel-manager-host-inventory`,
`container-manager-lifecycle`, `lgtm-alertmanager-alerts`,
`uptime-kuma-sync`, `ssl-certificate-sweep`

## Gate

Applying a patch or restoring over live data waits for the **production** gate.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Track patch cadence, backup verification, restore tests, certificate and domain expiry, and uptime incidents; triage from monitor and log evidence; list lapsed duties.

## Steps

1. Track patch cadence. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"hosts": [...]}}`. Compare each host's last patch date to the profile cadence.
   - Run: `act`
   - Verify: Verify that all lapsed hosts are listed with their age.
2. Verify backups. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"hosts": [...], "period": "<period>"}}`. List backups that have not been verified in the last period.
   - Run: `act`
   - Verify: Confirm each verification result.
3. Check certificate and domain expiry. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"hosts": [...]}}`. List certificates expiring within 30 days.
   - Run: `act`
   - Verify: Verify each expiry date.
4. Triage an incident. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"severity": "<sev>", "status": "<status>"}}`. Correlate alerts with log evidence from the remote execution system.
   - Run: `act`
   - Verify: Verify each incident has evidence.
5. List lapsed duties. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"lapsed_patches": [...], "unverified_backups": [...], "expiring_certs": [...], "unresolved_incidents": [...]}}`.
   - Run: `act`
   - Verify: Verify that each category is represented in the report.

## Outputs

- Verify that each category is represented in the report.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that all lapsed hosts are listed with their age | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Confirm each verification result | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify each expiry date | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Verify each incident has evidence | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that each category is represented in the report | Stop, read the output of `act`, fix the input it names and run the step again. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Host unreachable | Network or tunnel failure | Skip the host and note the failure; continue to next host. |
| Backup verification failed | Corrupt or missing backup | Report the backup as unverified and escalate. |
| Alert manager unavailable | Service down | Report and stop with `waiting` state. |
| Production gate denied | Patch blocked | Report and end with `blocked` state. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
