# US-DEPENDENCY-MODERNIZER — Bump PyPI dependencies in pyproject.toml

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/dependency-modernizer/`
Part: skills.library — Skill library
Depends-on: tomlkit (for formatting-preserving TOML edits), PyPI.
Code: `tests/test_dependency_modernizer.py`

## User Scenarios & Testing

### User Story 1 - Bump PyPI dependencies to newest version (Priority: P1)

A maintainer needs to bump every PyPI-resolvable dependency in pyproject.toml files to its newest version, preserving formatting via tomlkit round-trip edits. The skill safely skips workspace members, CVE-pinned floors, and complex specs.

**Acceptance Scenarios**:.

1. **Given** a repository with pyproject.toml, **When** the skill runs bump_dependencies.py, **Then** it resolves each dependency in [project].dependencies and [project.optional-dependencies] to its newest version on PyPI, rewrites the specifier to `>=<latest>`, preserves all comments/formatting via tomlkit, and reports any errors without aborting.

### User Story 2 - Enforce two-phase reconciliation (Priority: P1)

The skill only performs the bump. Reconciliation (lockfile regeneration + test suite) is a separate step.

**Acceptance Scenarios**:.

1. **Given** the skill runs, **When** the test reads the execution section, **Then** it finds the explicit "two-phase caveat": step 1 is the bump, step 2 is `uv lock` + test suite. They are never combined.
2. **Given** a dry-run is requested, **When** the skill runs with --dry-run, **Then** it writes no changes and reports what would have changed.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares three failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a package listed in errors (PyPI name 404), **When** the workflow detects this, **Then** it checks the name on PyPI with `pip index versions`, fixes or adds --skip, and reruns.
2. **Given** lock resolution fails after bump, **When** the workflow detects this, **Then** it edits the specifier in pyproject.toml or reruns with a different --keep-caps choice, then runs `uv lock` again.
3. **Given** tomlkit import error, **When** the workflow detects this, **Then** it runs `pip install tomlkit` in the environment.

## Edge Cases

- PyPI name 404 or network failure: check on PyPI, fix name or add --skip.
- Lock resolution fails (new floor conflicts with preserved cap): edit specifier or use different --keep-caps.
- tomlkit not installed: install it.

## Requirements

- **FR-001**: The skill resolves each dependency to its newest version on PyPI. Rows: `US-DEPENDENCY-MODERNIZER-R001`, `US-DEPENDENCY-MODERNIZER-R001.1` to `.5`.
- **FR-002**: The skill enforces two-phase reconciliation (bump then lock + test). Rows: `US-DEPENDENCY-MODERNIZER-R002`.
- **FR-003**: The skill has three failure recovery cases. Rows: `US-DEPENDENCY-MODERNIZER-R003`, `US-DEPENDENCY-MODERNIZER-R003.1` to `.3`.

## Success Criteria

- **SC-001**: The skill bumps all resolvable dependencies and preserves formatting. Rows: `US-DEPENDENCY-MODERNIZER-R001.1` through `.5`.
- **SC-002**: The bump and reconciliation are separate steps. Rows: `US-DEPENDENCY-MODERNIZER-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-DEPENDENCY-MODERNIZER-R003.1` through `.3`.

## Assumptions

- tomlkit is available for formatting-preserving edits.
- The PyPI API is accessible for version resolution.
- uv is available for lockfile regeneration.

## Why a new spec

No spec owns the dependency-modernizer skill that bumps PyPI dependencies in pyproject.toml files.

## Scope and interfaces

In scope: the dependency-modernizer skill, its five steps, and three failure recovery cases.

Out of scope: the PyPI API, the individual packages being bumped, and the lockfile generation tools.
