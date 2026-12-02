---
name: website-release
description: >-
  Open a content merge request, read its pipeline result, promote a
  digest-pinned build after approval, verify the live site and write a deploy
  record. Use when releasing a website update.
license: MIT
metadata:
  spec_digest: '9d35f76cf973419c9dfd87554a587f75067cfddc9f75d79b89f310476cebfc5c'
  version: '1.7.0'
  domain: business-roles
  skill_type: skill
  tags: [website, release, deployment, publishing]
---

# Website Release

Opens merge requests, promotes builds and verifies live sites.

## Profile inputs

The skill reads from the business profile: `git_host`, `build_system`,
`deploy_target`, `publish_gate` (bool — whether promotion needs the publish gate).

## Composes

`gitlab-merge-request-create`, `gitlab-pipelines`,
`container-manager-kubernetes-operations`, `uptime-kuma-sync`

## Gate

Promotion waits for the **publish** gate. The skill refuses a tag-only reference.

## Steps

1. Open the content merge request. Call `act` with
   `op="git.create_merge_request"` and `params={"branch": "<branch>",
   "target": "<target>"}`. Verify that the response returns the merge request
   id and url.
2. Read the pipeline result. Call `act` with
   `op="git.read_pipeline"` and `params={"merge_request_id": "<id>"}`.
   Verify that the pipeline status is `passed` or `failing`. Refuse to proceed
   if the pipeline is red (failing).
3. Promote the digest-pinned build. Call `act` with
   `op="deploy.promote"` and `params={"digest": "<digest>", "target":
   "<target>"}`. If the profile marks promotion as gated, request the publish
   gate and wait for a grant. Verify the promotion succeeded.
4. Verify the live site. Call `act` with
   `op="uptime.check_site"` and `params={"url": "<url>", "expected_content":
   "<content>"}`. Verify that the site responds with the expected content.
5. Write the deploy record. Call `act` with
   `op="deploy.record"` and `params={"merge_request_id": "<id>", "digest":
   "<digest>", "promotion_time": "<time>", "verification": "passed"}`.
   Verify that the record is stored.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Pipeline failing | Build or test failure | Stop and report; do not promote. |
| Promotion rejected | Invalid digest or permission | Report the rejection and end with `blocked`. |
| Uptime check fails | Site not responding | Report and retry once; if still failing, stop. |
| Tag-only reference | No content change, only tag | Refuse to proceed with a tag-only reference. |

<!-- spec:begin -->
## Goal

Open merge requests, promote builds, and verify live sites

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
- none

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
