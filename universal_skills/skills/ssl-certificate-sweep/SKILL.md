---
name: ssl-certificate-sweep
skill_type: workflow
description: >-
  Connect to a supplied set of targets, parse their TLS certificates for
  expiration and grade, and render the results as a formatted sweep report. Use
  when a fleet operator needs a recurring certificate-expiry report; this
  workflow is read-only and does not rotate or reissue certificates.
domain: health-workflows
license: MIT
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
metadata:
  spec_digest: 'b2be0eabea6ff3eac56b8e2176aae348c557b9382a8738486159c539fa8fcd2f'
  version: '1.7.0'
  author: Knuckles-Team
---

# SSL Certificate Sweep Workflow

Compose the named atomic skills without adding new certificate logic here.

## Inputs

Provide the target host/endpoint list.

## Steps

1. Check the targets by invoking `$ssl-expiry-checker` with the host list. Verify that `expiry_report` has one entry per target with `days_remaining` and `status`.
2. Render the report by invoking `$document-converter` with `expiry_report`. Verify that `sweep_document` exists and lists every target.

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

<!-- spec:begin -->
## Goal

TLS certificate expiry sweep and report

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_orchestrate`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
