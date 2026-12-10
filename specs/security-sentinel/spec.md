# US-SECURITY-SENTINEL — Review vulnerabilities, scan for secrets, review access grants

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/security-sentinel/`
Part: skills.library — Skill library
Depends-on: arbora act/op, github-dependabot-review, gitlab-vulnerabilities, okta-access-management, security-tools.
Code: `tests/test_security_sentinel.py`

## User Scanners & Testing

### User Story 1 - Rank vulnerabilities by severity and propose fixes without applying (Priority: P1)

An operator needs to review dependency and image vulnerabilities, scan for exposed secrets, review access grants, rank findings by severity, and propose fixes — without applying them. Uses the production gate — rotating credentials needs a grant.

**Acceptance Scanners**.

1. **Given** a security review request, ** When** the operator loads security-sentinel, ** Then** it reviews dependency vulnerabilities (act op=security.read_dependencies, returns open findings with severity and package), scans for exposed secrets (act op=security.scan_secrets, returns exposed secrets with location), reviews access grants (act op=okta.read_grants, returns access grant list), and ranks findings by severity (proposes fixes without applying them).

## Edge Cases

- Dependency read fails: retry with different state filter.
- Secret scan fails: check target scope and retry.
- Access grant read fails: retry with different grant filter.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-SECURITY-SENTINEL-R001`, `US-SECURITY-SENTINEL-R001.1` to `.4`.
- **FR-002**: The workflow enforces the production gate before rotating credentials. Rows: `US-SECURITY-SENTINEL-R002`.
- **FR-003**: The workflow proposes fixes without applying them. Rows: `US-SECURITY-SENTINEL-R003`.

## Success Criteria

- **SC-001**: The workflow reviews dependencies, scans secrets, reviews grants, and ranks. Rows: `US-SECURITY-SENTINEL-R001.1` through `.4`.
- **SC-002**: Production gate enforces before credential rotation. Rows: `US-SECURITY-SENTINEL-R002`.

## Assumptions

- The arbora MCP server is accessible.
- GitHub, GitLab, OKTA, and security-tools are configured.

## Why a new spec

No spec owns the security-sentinel skill that reviews vulnerabilities and proposes fixes.

## Scope and interfaces

In scope: the security-sentinel skill and its four steps.

Out of scope: the individual vulnerabilities, the arbora act/op calls, and the monitored systems.
