# US-WEBSITE-RELEASE — Open merge requests, promote builds, and verify live sites

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/website-release/`
Part: skills.library — Skill library
Depends-on: arbora act/op, gitlab-merge-request-create, gitlab-pipelines, container-manager-kubernetes-operations, uptime-kuma-sync.
Code: `tests/test_website_release.py`

## User Scanners & Testing

### User Story 1 - Release a website: open MR, read pipeline, promote build, verify live site (Priority: P1)

An operator needs to open a content merge request, read its pipeline result, promote a digest-pinned build after approval, verify the live site, and write a deploy record. Uses the publish gate — promotion needs a grant and refuses tag-only references.

**Acceptance Scanners**.

1. **Given** a website to release, ** When** the operator loads website-release, ** Then** it opens the content merge request (act op=git.create_merge_request, returns MR id and url), reads the pipeline result (act op=git.read_pipeline, returns pipeline status), promotes the build after approval (act op=git.promote_build, publish gate enforced, refuses tag-only reference), verifies the live site (act op=uptime.check, returns live site status), and writes a deploy record (act op=deploy.record, returns deploy record id).

## Edge Cases

- MR creation fails: check branch and target and retry.
- Pipeline read fails: retry with different MR id.
- Promotion fails: check publish gate and retry.
- Live site verification fails: check deploy target and retry.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-WEBSITE-RELEASE-R001`, `US-WEBSITE-RELEASE-R001.1` to `.5`.
- **FR-002**: The workflow enforces the publish gate before promotion. Rows: `US-WEBSITE-RELEASE-R002`.
- **FR-003**: The workflow refuses tag-only references. Rows: `US-WEBSITE-RELEASE-R003`.

## Success Criteria

- **SC-001**: The workflow opens MR, reads pipeline, promotes, verifies, and records. Rows: `US-WEBSITE-RELEASE-R001.1` through `.5`.
- **SC-002**: Publish gate enforces before promotion. Rows: `US-WEBSITE-RELEASE-R002`.

## Assumptions

- The arbora MCP server is accessible.
- GitLab, container manager, and Uptime Kuma are configured.

## Why a new spec

No spec owns the website-release skill that opens merge requests, promotes builds, and verifies live sites.

## Scope and interfaces

In scope: the website-release skill and its five steps.

Out of scope: the individual merge requests, the arbora act/op calls, and the GitLab system.
