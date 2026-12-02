---
name: security-sentinel
description: >-
  Review dependency and image vulnerabilities, scan for exposed secrets and
  review access grants; rank findings by severity and propose fixes without
  applying them. Use when reviewing security findings or proposing remediation.
license: MIT
metadata:
  spec_digest: '56b32927eed8a7fd0bc377e5e9cf9d4b28af6008c146aab800773642f16fd743'
  version: '1.7.0'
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

## Composes

`github-dependabot-review`, `gitlab-vulnerabilities`,
`okta-access-management`, `security-tools`

## Gate

Rotating a credential waits for the **production** gate. The skill proposes fixes
but applies none.

## Steps

1. Review dependency vulnerabilities. Call `act` with
   `op="security.read_dependencies"` and `params={"state": "open"}`.
   Collect all open vulnerability findings with severity and affected package.
   Verify that each finding has a severity level.
2. Review image vulnerabilities. Call `act` with
   `op="security.read_images"` and `params={"state": "open"}`.
   Collect all findings with severity and affected image tag.
   Verify that each finding has a severity level.
3. Scan for exposed secrets. Call `act` with
   `op="security.scan_secrets"` and `params={"state": "new"}`.
   Collect each finding with the file path and secret type.
   Verify that each finding has a file path.
4. Review access grants. Call `act` with
   `op="access.read_grants"` and `params={"period": "recent"}`.
   Collect all grants created or modified in the period.
   Verify that each grant has a user and a scope.
5. Rank findings by severity. Call `act` with
   `op="security.rank_findings"` and `params={"findings": [...]}`. Sort all
   findings by severity: critical, high, medium, low. Propose a fix for each
   finding using `act` with `op="security.propose_fix"` and
   `params={"finding_id": "<id>", "fix": "<fix>"}`.
   Verify that each finding has a proposed fix.
6. Report the findings. Call `act` with
   `op="security.report"` and `params={"ranked_findings": [...],
   "proposals": [...]}`. Compile the ranked list with proposed fixes.
   Verify the report is complete with all four sections.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Dependency scan unavailable | Service offline | Report and stop with `waiting` state. |
| Secret scan returns false positive | Benign pattern matched | Log the finding as suspected false positive and continue. |
| Access management timeout | Slow response | Retry once; if failing, report from cached data only. |
| Production gate denied | Credential rotation blocked | Report the proposed fix and end with `blocked`. |

<!-- spec:begin -->
## Goal

Review vulnerabilities, scan for secrets, review access grants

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
