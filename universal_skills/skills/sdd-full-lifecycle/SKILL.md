---
name: sdd-full-lifecycle
domain: development-workflows
skill_type: workflow
description: >-
  Compose intake, tracked Spec Kit specification, task planning, verification,
  implementation, and testing for an approved change with a supplied design plan.
license: MIT
requires: []
agent: sdd-lifecycle-orchestrator
team_config:
  name: sdd-full-lifecycle-team
  task_pattern: spec-driven development from intake through automated verification
  execution_mode: sequential
  specialist_ids:
    - speckit-specify
    - speckit-plan
    - speckit-tasks
    - speckit-analyze
    - sdd-implementer
    - automated-test-runner
tags: [sdd, specification, planning, implementation, testing]
concept: CONCEPT:DEV-001
metadata:
  spec_digest: 'ebc180bf52e31ba0d288b91b1ab02571ce3439b53c4c24d0811e4b2539c71bc0'
  version: '1.7.0'
  author: Knuckles-Team
---

# SDD Full Lifecycle Workflow

## Steps

1. Write the specification with `$speckit-specify` from the workflow request. Verify that `specification` exists under a tracked `specs/<stable-id>/` directory.
2. Produce the design plan with `$speckit-plan` from `specification`. Verify that `specs/<stable-id>/plan.md` is present, since the workflow must stop before task planning if the design is absent.
3. Generate tasks with `$speckit-tasks` from `specification`, `plan.md` and the design artifacts. Verify that `tasks` lists each requirement with an owner file.
4. Analyze the artifacts for consistency with `$speckit-analyze`. Verify that `verified_specification` reports no unresolved gaps between spec, plan and tasks.
5. Implement the tasks with `$sdd-implementer` using `verified_specification` and `tasks`. Verify that `implementation_result` lists each completed task.
6. Run the tests with `$automated-test-runner` on `implementation_result`. Verify that `test_result` reports all tests passed.

### Step 0: speckit-specify [skill: speckit-specify]

Invoke `$speckit-specify` with the workflow request.

Expected: `specification`

### Step 1: speckit-plan [skill: speckit-plan] [depends_on: Step 0]

Invoke `$speckit-plan` with `specification` and the supplied design plan.

Expected: `plan`

### Step 2: speckit-tasks [skill: speckit-tasks] [depends_on: Step 1]

Invoke `$speckit-tasks` with `specification`, `plan.md` and the design artifacts.

Expected: `tasks`

### Step 3: speckit-analyze [skill: speckit-analyze] [depends_on: Step 2]

Invoke `$speckit-analyze` with `specification`, `plan.md` and `tasks`.

Expected: `verified_specification`

### Step 4: sdd-implementer [skill: sdd-implementer] [depends_on: Step 3]

Invoke `$sdd-implementer` with `verified_specification` and `tasks`.

Expected: `implementation_result`

### Step 5: automated-test-runner [skill: automated-test-runner] [depends_on: Step 4]

Invoke `$automated-test-runner` with `implementation_result`.

Expected: `test_result`

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Task planning cannot start | `plan.md` or design artifacts are absent | Run the repository's Spec Kit plan command to create `specs/<stable-id>/plan.md` and re-run `$speckit-tasks`. |
| Analysis reports gaps | Tasks do not cover a requirement | Add the missing task through `$speckit-tasks` and re-run `$speckit-analyze`. |
| Tests fail after implementation | A task was implemented incorrectly | Read the failing test in `test_result`, fix the cited task with `$sdd-implementer`, and re-run `$automated-test-runner`. |
| A step violates the constitution | Output conflicts with `.specify/memory/constitution.md` | Adjust the artifact to satisfy the cited article and repeat the step. |

## Execution

The workflow input must include a tracked `specs/<stable-id>/plan.md` and applicable design artifacts produced with the repository’s Spec Kit plan command. The current DAG has no atomic plan-generation skill; it must stop before task planning if the design is absent. `.specify/memory/constitution.md` governs each step. Git-tracked `specs/` files are authoritative; KG sync is derived.

- **Run first:** Step 0 — `$speckit-specify`.
- **After Step 0:** Step 1 — `$speckit-plan`.
- **After Step 1:** Step 2 — `$speckit-tasks`.
- **After Step 2:** Step 3 — `$speckit-analyze`.
- **After Step 3:** Step 4 — `$sdd-implementer`.
- **After Step 4:** Step 5 — `$automated-test-runner`.

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.

## Delivery practice

Follow the [delivery practice reference](https://github.com/Knuckles-Team/pipelines/blob/main/reference/delivery-practice.md) for waiting, branches, merge holds, worktree safety and verification. The [constitution](https://github.com/Knuckles-Team/pipelines/blob/main/.specify/memory/constitution.md) holds the binding articles: XXVIII (merges and releases), XXIX (checks tell the truth), XVIII (landed means reachable), XXV (small units) and XXXII (written text is self-evident: every pull request, review or issue comment and commit message states what changed, why, the behaviour impact and how it was verified, in plain words, with no hostname, private domain, local path, internal tool, private repository, workflow jargon or private handoff pointer, and every spec row ID beside its one-line meaning).

<!-- spec:begin -->
## Goal

SDD Full Lifecycle Workflow

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_orchestrate`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
