---
name: ssl-certificate-sweep
description: >-
  Connect to a supplied set of targets, parse their TLS certificates for
  expiration and grade, and render the results as a formatted sweep report. Use
  when a fleet operator needs a recurring certificate-expiry report; this
  workflow is read-only and does not rotate or reissue certificates.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '5597bf840eb785883e851224681647a0b85aaf7a3f9114679137295751ddb0f3'
  version: '1.9.0'
  author: Knuckles-Team
  skill_type: workflow
  domain: health-workflows
  requires: []
  agent: infra-health-orchestrator
  team_config:
    name: ssl-certificate-sweep-team
    task_pattern: TLS expiry sweep and report generation
    execution_mode: sequential
    specialist_ids:
      - ssl-expiry-checker
      - document-converter
  tags: [health, infrastructure, ssl, security]
  concept: CONCEPT:HEALTH-001
---

# SSL Certificate Sweep Workflow

Compose the named atomic skills without adding new certificate logic here.

## Inputs

Provide the target host/endpoint list.

<!-- spec:begin -->
## Goal

Connect to a supplied set of targets, parse their TLS certificates for expiration and grade, and render the results as a formatted sweep report.

## Steps

1. Check the targets by invoking `$ssl-expiry-checker` with the host list.
   - Run: `$ssl-expiry-checker`
   - Verify: `expiry_report` has one entry per target with `days_remaining` and `status`.
2. Render the report by invoking `$document-converter` with `expiry_report`.
   - Run: `$document-converter`
   - Verify: `sweep_document` exists and lists every target.

## Outputs

- `sweep_document` exists and lists every target.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `expiry_report` has one entry per target with `days_remaining` and `status` | Verify the name with `dig +short <host>`, correct the target list, and re-invoke `$ssl-expiry-checker`. |
| Step 2 fails | The check did not hold: `sweep_document` exists and lists every target | Re-run `$ssl-expiry-checker` until `expiry_report` is populated, and pass it to `$document-converter`. |
<!-- spec:end -->

### Step 0: ssl-expiry-checker [skill: ssl-expiry-checker]

Invoke `$ssl-expiry-checker` with the workflow inputs to connect to
the targets and parse expiration and security grade.

Expected: `expiry_report`

### Step 1: document-converter [skill: document-converter] [depends_on: Step 0]

Invoke `$document-converter` with `expiry_report` to render it as a
formatted Markdown/PDF sweep report.

Expected: `sweep_document`

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Target shows an ERROR status | Host does not resolve or port is closed | Verify the name with `dig +short <host>`, correct the target list, and re-invoke `$ssl-expiry-checker`. |
| `sweep_document` is empty | `expiry_report` was empty | Re-run `$ssl-expiry-checker` until `expiry_report` is populated, and pass it to `$document-converter`. |
| Handshake fails on a private service | Untrusted CA or self-signed certificate | Record the target as ERROR in the report and add the CA to the trust store before re-checking. |

## Output

Return `expiry_report` and `sweep_document`. Does not rotate or reissue
certificates.

## Execution

- **Run first:** Step 0 — `$ssl-expiry-checker`.
- **After level 0:** Step 1 — `$document-converter`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
