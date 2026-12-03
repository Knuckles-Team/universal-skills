---
name: website-release
description: >-
  Open a content merge request, read its pipeline result, promote a
  digest-pinned build after approval, verify the live site and write a deploy
  record. Use when releasing a website update.
license: MIT
metadata:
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

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`gitlab-merge-request-create`, `gitlab-pipelines`,
`container-manager-kubernetes-operations`, `uptime-kuma-sync`

## Gate

Promotion waits for the **publish** gate. The skill refuses a tag-only reference.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

## Steps

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

1. Open the content merge request. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"branch": "<branch>",
   "target": "<target>"}}`. Verify that the response returns the merge request
   id and url.
2. Read the pipeline result. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"merge_request_id": "<id>"}}`.
   Verify that the pipeline status is `passed` or `failing`. Refuse to proceed
   if the pipeline is red (failing).
3. Promote the digest-pinned build. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"digest": "<digest>", "target":
   "<target>"}}`. If the profile marks promotion as gated, request the publish
   gate and wait for a grant. Verify the promotion succeeded.
4. Verify the live site. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"url": "<url>", "expected_content":
   "<content>"}}`. Verify that the site responds with the expected content.
5. Write the deploy record. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"merge_request_id": "<id>", "digest":
   "<digest>", "promotion_time": "<time>", "verification": "passed"}}`.
   Verify that the record is stored.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Pipeline failing | Build or test failure | Stop and report; do not promote. |
| Promotion rejected | Invalid digest or permission | Report the rejection and end with `blocked`. |
| Uptime check fails | Site not responding | Report and retry once; if still failing, stop. |
| Tag-only reference | No content change, only tag | Refuse to proceed with a tag-only reference. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
