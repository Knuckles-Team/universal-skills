# US-GITLAB-REPOSITORY-SEEDER — Provision GitLab repositories with tokens and seed files

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/gitlab-repository-seeder/`
Part: skills.library — Skill library
Depends-on: gitlab-mcp (project tools, token management).
Code: `tests/test_gitlab_repository_seeder.py`

## User Scenarios & Testing

### User Story 1 - Create GitOps repositories with tokens and seed files (Priority: P1)

A developer needs to create GitOps project repositories, generate scoped Personal Access Tokens, and seed initial repository file structures using gitlab-mcp.

**Acceptance Scenarios**.

1. **Given** a list of GitOps repositories to create, **When** the developer loads gitlab-repository-seeder, **Then** it creates empty private projects with main default branch (gitlab-mcp project tools, verifies project list shows each new project and main branch), seeds initial files (commits docker-compose.yml or swarm-stack.yml plus readme, verifies file listing includes committed files), and generates scoped access tokens with read_repository or write_repository scope (gitlab-mcp token management, token record lists scope and value handed only to GitOps sync consumer).

### User Story 2 - Enforce scoped token handling (Priority: P1)

The workflow must only hand token values to the GitOps sync consumer, never to general output.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads Step 3, **Then** it finds the explicit "handed only to the GitOps sync consumer" requirement.

## Edge Cases

- Project creation fails: retry with different project name.
- Seed file commit fails: check file format and retry.
- Token generation fails: retry with different scope.

## Requirements

- **FR-001**: The workflow invokes three steps. Rows: `US-GITLAB-REPOSITORY-SEEDER-R001`, `US-GITLAB-REPOSITORY-SEEDER-R001.1` to `.3`.
- **FR-002**: The workflow enforces scoped token handling. Rows: `US-GITLAB-REPOSITORY-SEEDER-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-GITLAB-REPOSITORY-SEEDER-R003`.

## Success Criteria

- **SC-001**: The workflow creates projects, seeds files, and generates tokens. Rows: `US-GITLAB-REPOSITORY-SEEDER-R001.1` through `.3`.
- **SC-002**: Token values are only handed to the GitOps sync consumer. Rows: `US-GITLAB-REPOSITORY-SEEDER-R002`.

## Assumptions

- gitlab-mcp is available.
- The GitLab instance is accessible.

## Why a new spec

No spec owns the gitlab-repository-seeder skill that provisions GitLab repositories with tokens and seed files.

## Scope and interfaces

In scope: the gitlab-repository-seeder skill and its three steps.

Out of scope: the individual GitLab projects, the gitlab-mcp server, and the GitOps sync consumer.
