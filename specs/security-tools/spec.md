# US-SECURITY-TOOLS — Analyze Sentry errors, ownership, threat models

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/security-tools/`
Part: skills.library — Skill library
Depends-on: sentry_api.py, run_ownership_map.py, query_ownership.py, findings_filter.py (scripts).
Code: `tests/test_security_tools.py`

## User Scenarios & Testing

### User Story 1 - Check Sentry errors, ownership, and threat models (Priority: P1)

An operator needs security analysis tools: checking Sentry error logs, conducting threat models, analyzing source code git repositories for security ownership and bus factors, and applying security best practices.

**Acceptance Scenarios**.

1. **Given** a security analysis task, **When** the operator loads security-tools, **Then** it picks the analysis (Sentry errors, ownership/bus factor, threat model, or false-positive filtering), exports SENTRY_AUTH_TOKEN and runs sentry_api.py (lists issues or drills into one issue id), builds ownership map (run_ownership_map.py, produces people.csv/files.csv/edges.csv), queries the map (query_ownership.py, lists sensitive files held by a single maintainer), and filters findings (findings_filter.py, stats accounts for each excluded finding).

### User Story 2 - Enforce security analysis scope (Priority: P1)

The workflow must pick the correct analysis type based on the user's request.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads Step 1, **Then** it finds the explicit "Pick the analysis from the request" requirement.

## Edge Cases

- Sentry rejects URL: set https:// URL with SSL_CERT_FILE.
- Sentry auth error: export fresh token with read scope.
- No CSV files found: fix --data-dir or rebuild ownership map.
- Ownership map empty/slow: fetch full history or limit with --since.

## Requirements

- **FR-001**: The workflow supports four analysis types. Rows: `US-SECURITY-TOOLS-R001`, `US-SECURITY-TOOLS-R001.1` to `.4`.
- **FR-002**: The workflow enforces security analysis scope. Rows: `US-SECURITY-TOOLS-R002`.
- **FR-003**: The workflow has four failure recovery cases. Rows: `US-SECURITY-TOOLS-R003`.

## Success Criteria

- **SC-001**: The workflow supports Sentry, ownership, threat model, and findings filtering. Rows: `US-SECURITY-TOOLS-R001.1` through `.4`.
- **SC-002**: Correct analysis type is picked based on request. Rows: `US-SECURITY-TOOLS-R002`.

## Assumptions

- Scripts are available in the skill directory.
- SENTRY_AUTH_TOKEN and SENTRY_BASE_URL are configured for Sentry analysis.

## Why a new spec

No spec owns the security-tools skill that analyzes Sentry errors, ownership, and threat models.

## Scope and interfaces

In scope: the security-tools skill and its four analysis types.

Out of scope: the individual Sentry projects, git repositories, threat models, and the scripts.
