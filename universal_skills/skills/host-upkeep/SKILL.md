---
name: host-upkeep
description: >-
  Track patch cadence, backup verification, restore tests, certificate and
  domain expiry, and uptime incidents; triage from monitor and log evidence;
  list lapsed duties. Use when checking host health or triaging an incident.
license: MIT
metadata:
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
