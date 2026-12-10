# US-GIT-IN-SHARED-REPOS — Safe git operations in multi-worktree repositories

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/git-in-shared-repos/`
Part: skills.library — Skill library
Depends-on: git worktree, git stash, git add -A safety checks.
Code: `tests/test_git_in_shared_repos.py`

## User Scenarios & Testing

### User Story 1 - Prevent git operations that corrupt shared repositories (Priority: P1)

Three git operations are unsafe in multi-worktree repositories: harness-managed automatic worktree isolation (writes `core.bare = true` into the shared config), git stash (keeps state in the shared location), and git add -A/- (keeps state in the shared location). The skill prevents these operations before they run.

**Acceptance Scenarios**:.

1. **Given** a shared repository with multiple worktrees, **When** a developer tries to run any of the three unsafe operations, **Then** the skill warns against it and suggests the safe alternative (run `git worktree list` first, use per-worktree isolation).
2. **Given** `core.bare = true` was written into the shared config, ** When** the skill detects this, ** Then** it instructs the user to run `git config core.bare false` to repair.

### User Story 2 - Verify worktree isolation before operations (Priority: P1)

Before running any of the three unsafe operations, the skill must check for concurrent worktrees.

**Acceptance Scenarios**:.

1. **Given** a repository, ** When** the skill checks for safety, ** Then** it runs `git worktree list` and assumes any other linked worktree may have a concurrent session.
2. **Given** the skill text, ** When** the test reads the three unsafe operations, ** Then** it finds git stash, git add -A/-, and harness-managed isolation all listed.

## Edge Cases

- `core.bare = true` in shared config: repair with `git config core.bare false`.
- Multiple concurrent sessions: `git worktree list` before any operation.

## Requirements

- **FR-001**: The skill identifies three unsafe git operations in shared repos. Rows: `US-GIT-IN-SHARED-REPOS-R001`, `US-GIT-IN-SHARED-REPOS-R001.1` to `.3`.
- **FR-002**: The skill prevents these operations from corrupting concurrent sessions. Rows: `US-GIT-IN-SHARED-REPOS-R002`.
- **FR-003**: The skill instructs repair of `core.bare = true` corruption. Rows: `US-GIT-IN-SHARED-REPOS-R003`.

## Success Criteria

- **SC-001**: All three unsafe operations are documented. Rows: `US-GIT-IN-SHARED-REPOS-R001.1` through `.3`.
- **SC-002**: The skill prevents operations from mutating shared state. Rows: `US-GIT-IN-SHARED-REPOS-R002`.

## Assumptions

- git worktree operations are supported.
- The shared `$GIT_COMMON_DIR` config exists in multi-worktree repositories.

## Why a new spec

No spec owns the git-in-shared-repos skill that prevents unsafe git operations in multi-worktree repositories.

## Scope and interfaces

In scope: the git-in-shared-repos skill, its three unsafe operations, and the repair procedure.

Out of scope: git itself, the individual repositories, and the harness worktree tool.
