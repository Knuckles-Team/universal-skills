# US-WORKSPACE-MANAGER — Manage development workspace operations

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/workspace-manager/`
Part: skills.library — Skill library
Depends-on: git, file system tools, workspace utilities.
Code: `tests/test_workspace_manager.py`

## User Scenarios & Testing

### User Story 1 - Manage development workspace operations (Priority: P1)

A developer needs to manage workspace operations: creating worktrees, managing branches, syncing with remotes, and maintaining workspace health.

**Acceptance Scenarios**:.

1. **Given** a development task, ** When** the developer invokes workspace-manager, ** Then** it creates an isolated worktree, manages branches, syncs with remotes, and maintains workspace health by cleaning up stale worktrees and branches.

### User Story 2 - Enforce safe workspace practices (Priority: P1)

The skill enforces safe workspace practices: use git worktree add, never edit a shared checkout, never git stash, never git add -A.

**Acceptance Scenarios**:.

1. **Given** the workspace-manager skill, ** When** the test reads it, ** Then** it finds the safe workspace practices list.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a worktree creation fails, ** When** the skill detects this, ** Then** it checks the branch name and retries.
2. **Given** a remote sync fails, ** When** the skill detects this, ** Then** it checks network connectivity and retries.

## Edge Cases

- Worktree creation fails: check branch name, retry.
- Remote sync fails: check network, retry.

## Requirements

- **FR-001**: The skill manages workspace operations. Rows: `US-WORKSPACE-MANAGER-R001`, `US-WORKSPACE-MANAGER-R001.1` to `.8`.
- **FR-002**: The skill enforces safe workspace practices. Rows: `US-WORKSPACE-MANAGER-R002`.
- **FR-003**: The skill has failure recovery cases. Rows: `US-WORKSPACE-MANAGER-R003`.

## Success Criteria

- **SC-001**: The skill manages all workspace operations. Rows: `US-WORKSPACE-MANAGER-R001.1` through `.8`.
- **SC-002**: Safe workspace practices are enforced. Rows: `US-WORKSPACE-MANAGER-R002`.

## Assumptions

- Git worktree operations are supported.
- Network access to remotes is available.

## Why a new spec

No spec owns the workspace-manager capability that manages development workspace operations.

## Scope and interfaces

In scope: the workspace-manager skill, its operations, safe practices, and failure recovery cases.

Out of scope: git itself, the individual repositories, and remote servers.
