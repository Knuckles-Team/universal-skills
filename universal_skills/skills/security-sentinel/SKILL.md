---
name: security-sentinel
description: >-
  Review dependency and image vulnerabilities, scan for exposed secrets and
  review access grants; rank findings by severity and propose fixes without
  applying them. Use when reviewing security findings or proposing remediation.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '504694bcb31d79af6383a3eeaa1fb443a0f848433e4118ac30977b8cf2249360'
  version: '1.9.0'
  domain: business-roles
  skill_type: skill
  tags: [security, vulnerabilities, secrets, access]
---

# Security Sentinel

Reviews vulnerabilities, scans for secrets and reviews access grants.

## Profile inputs

The skill reads from the business profile: `severity_threshold` (minimum
severity to report), `production_gate` (bool — whether rotating credentials
needs the production gate).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`github-dependabot-review`, `gitlab-vulnerabilities`,
`okta-access-management`, `security-tools`

## Gate

Rotating a credential waits for the **production** gate. The skill proposes fixes
but applies none.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Review dependency and image vulnerabilities, scan for exposed secrets and review access grants; rank findings by severity and propose fixes without applying them.

## Steps

1. Review dependency vulnerabilities. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"state": "open"}}`. Collect all open vulnerability findings with severity and affected package.
   - Run: `act`
   - Verify: Verify that each finding has a severity level.
2. Review image vulnerabilities. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"state": "open"}}`. Collect all findings with severity and affected image tag.
   - Run: `act`
   - Verify: Verify that each finding has a severity level.
3. Scan for exposed secrets. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"state": "new"}}`. Collect each finding with the file path and secret type.
   - Run: `act`
   - Verify: Verify that each finding has a file path.
4. Review access grants. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"period": "recent"}}`. Collect all grants created or modified in the period.
   - Run: `act`
   - Verify: Verify that each grant has a user and a scope.
5. Rank findings by severity. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"findings": [...]}}`. Sort all findings by severity: critical, high, medium, low. Propose a fix for each finding using `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"finding_id": "<id>", "fix": "<fix>"}}`.
   - Run: `act`
   - Verify: Verify that each finding has a proposed fix.
6. Report the findings. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"ranked_findings": [...], "proposals": [...]}}`. Compile the ranked list with proposed fixes.
   - Run: `act`
   - Verify: Verify the report is complete with all four sections.

## Outputs

- Verify the report is complete with all four sections.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that each finding has a severity level | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Verify that each finding has a severity level | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify that each finding has a file path | Log the finding as suspected false positive and continue. |
| Step 4 fails | The check did not hold: Verify that each grant has a user and a scope | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that each finding has a proposed fix | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: Verify the report is complete with all four sections | Stop, read the output of `act`, fix the input it names and run the step again. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Dependency scan unavailable | Service offline | Report and stop with `waiting` state. |
| Secret scan returns false positive | Benign pattern matched | Log the finding as suspected false positive and continue. |
| Access management timeout | Slow response | Retry once; if failing, report from cached data only. |
| Production gate denied | Credential rotation blocked | Report the proposed fix and end with `blocked`. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
