---
name: host-upkeep
description: >-
  Track patch cadence, backup verification, restore tests, certificate and
  domain expiry, and uptime incidents; triage from monitor and log evidence;
  list lapsed duties. Use when checking host health or triaging an incident.
license: MIT
metadata:
  spec_digest: '3d7f4dff74bb072e0d375382df164f053cc4683e2ab2c92a73a0d29256abe200'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [infrastructure, host, upkeep, incidents]
---

# Host Keep-the-Lights-On

Tracks patch cadence, backups, certificates and incidents.

## Profile inputs

The skill reads from the business profile: `hosts` (list of host ids),
`patch_cadence` (days between patches), `production_gate` (bool).

## Composes

`tunnel-manager-remote-execution`, `tunnel-manager-host-inventory`,
`container-manager-lifecycle`, `lgtm-alertmanager-alerts`,
`uptime-kuma-sync`, `ssl-certificate-sweep`

## Gate

Applying a patch or restoring over live data waits for the **production** gate.

## Steps

1. Track patch cadence. Call `act` with
   `op="inventory.read_patch_status"` and `params={"hosts": [...]}`.
   Compare each host's last patch date to the profile cadence. Verify that all
   lapsed hosts are listed with their age.
2. Verify backups. Call `act` with `op="backup.verify"`
   and `params={"hosts": [...], "period": "<period>"}`. List backups that have
   not been verified in the last period. Confirm each verification result.
3. Check certificate and domain expiry. Call `act` with
   `op="ssl.read_certificates"` and `params={"hosts": [...]}`. List certificates
   expiring within 30 days. Verify each expiry date.
4. Triage an incident. Call `act` with `op="alerts.read_incidents"`
   and `params={"severity": "<sev>", "status": "<status>"}`. Correlate alerts
   with log evidence from the remote execution system. Verify each incident
   has evidence.
5. List lapsed duties. Call `act` with `op="host.report_lapsed"` and
   `params={"lapsed_patches": [...], "unverified_backups": [...],
   "expiring_certs": [...], "unresolved_incidents": [...]}`.
   Verify that each category is represented in the report.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Host unreachable | Network or tunnel failure | Skip the host and note the failure; continue to next host. |
| Backup verification failed | Corrupt or missing backup | Report the backup as unverified and escalate. |
| Alert manager unavailable | Service down | Report and stop with `waiting` state. |
| Production gate denied | Patch blocked | Report and end with `blocked` state. |

<!-- spec:begin -->
## Goal

Track patch cadence, backups, certificates, and incidents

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
