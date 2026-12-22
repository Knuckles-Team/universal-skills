# US-WORKSPACE-VALIDATOR — Validate workspace health and integrity

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/workspace-validator/`
Depends-on: git, workspace-health tools, workspace-inventory.
Code: `tests/test_workspace_validator.py`

## User Scenarios & Testing

### User Story 1 - Validate workspace health (Priority: P1)

A developer needs to validate the workspace health and integrity: check for stale worktrees, orphan branches, sync status, and overall workspace cleanliness.

**Acceptance Scenarios**:.

1. **Given** a workspace, ** When** the developer invokes workspace-validator, ** Then** it checks for stale worktrees, orphan branches, sync status, and reports a workspace health score with recommendations.

### User Story 2 - Enforce workspace health standards (Priority: P1)

The skill must detect and report all workspace health issues.

**Acceptance Scenarios**:.

1. **Given** a workspace with issues, ** When** the skill runs, ** Then** it reports all detected issues with actionable recommendations.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a git operation fails, ** When** the skill detects this, ** Then** it reports the specific failure and recommends manual intervention.

## Edge Cases

- Git operation fails: report and recommend manual intervention.

## Requirements

- **FR-001**: The skill validates workspace health across multiple dimensions. Rows: `US-WORKSPACE-VALIDATOR-R001`, `US-WORKSPACE-VALIDATOR-R001.1` to `.8`.
- **FR-002**: The skill reports actionable recommendations. Rows: `US-WORKSPACE-VALIDATOR-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-WORKSPACE-VALIDATOR-R003`.
- **FR-004**: The skill audits worktrees with the read `rm_worktree_audit`, deletes merged ones only with `rm_worktree_prune_merged` after approval, and names only tools the repository-manager connector serves. Rows: `US-WORKSPACE-VALIDATOR-R004`.

## Success Criteria

- **SC-001**: All workspace dimensions are checked. Rows: `US-WORKSPACE-VALIDATOR-R001.1` through `.8`.
- **SC-002**: Recommendations are actionable. Rows: `US-WORKSPACE-VALIDATOR-R002`.
- **SC-003**: No step names a tool that is not served. Rows: `US-WORKSPACE-VALIDATOR-R004`.

## Assumptions

- Git is available for workspace operations.
- Workspace-inventory data is accessible.

## Why a new spec

No spec owns the workspace-validator capability that validates workspace health and integrity.

## Scope and interfaces

In scope: the workspace-validator skill, its validation dimensions, and failure recovery cases.

Out of scope: git itself, the individual worktrees, and the workspace-inventory system.
