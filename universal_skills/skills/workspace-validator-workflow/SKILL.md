---
name: workspace-validator-workflow
description: Agent workflow for validating the workspace using repository-manager MCP tools, fixing issues concurrently across all projects until 0 errors remain, and optionally bumping versions and pushing. Use when the user asks to validate projects, run repository-manager validation, fix all project errors, or ensure all projects are valid.
metadata:
  version: '1.9.0'
  spec_digest: '6ff2da1f606f3bf50759f194839986eadb2e15f3b2f25ef775a28beb0d6e5eb7'
  version: '1.9.0'
  skill_type: workflow
  domain: development-workflows
  tags: ['validation', 'workspace', 'repository-manager', 'bugfix', 'workflow', 'dev-workflows']
  requires: ['repository-manager-mcp']
---

# workspace-validator-workflow Workflow

Autonomous workflow for systematically validating all projects in the workspace, reviewing and fixing the identified issues concurrently, and optionally publishing updates.

## ⚠️ Error Resolution Policy

> **CRITICAL:** When fixing validation errors, you MUST follow these rules:
>
> 1. **NEVER prefix variables with an underscore (`_`) to silence linting errors.** This is strictly prohibited. Renaming `var` to `_var` is not a fix — it's hiding the problem.
> 2. **Always determine root cause.** For every error, understand how the variable, implementation, or code was *intended* to function. Close the knowledge gap before making changes.
> 3. **Fix the real problem.** If a variable is unused because a feature is incomplete, complete the implementation. If it's genuinely dead code, remove it entirely — don't rename it.
> 4. **Troubleshoot ALL errors.** Every single error in the report must be understood and resolved at its root cause. No exceptions.

---

### Step 0: user-interaction
Clarify with the user if they only want to validate and fix issues, or if they also want to perform a phased bump (e.g. minor version) and phased push once 0 issues are found.
Expected: run_parameters

### Step 1: submit-validation [skill: repository-manager-mcp]
Submit validation using the `rm_projects_validate` tool. If the user requested a phased bump and phased push, pass `auto_bump=true`, `auto_push=true`, and the requested `bump_part` parameter. This ensures the ecosystem will automatically bump and publish on the very first run if 0 issues are found. Store the reports in `${MERISTEM_WORKSPACE_ROOT}/reports`.
Expected: job_id
Depends On: Step 0

### Step 2: monitor-validation [skill: repository-manager-mcp]
Poll for validation results by calling `rm_projects_validate_status` with `job_id="<the-returned-id>"`. While polling is active, do NOT wait idle. Dynamically inspect the output directory `${MERISTEM_WORKSPACE_ROOT}/reports/validation-reports-<ts>/` for newly created project results subdirectories (e.g. `wger-agent-results/`). As soon as a repository folder is created and populated with its project summary `summary_<repo_underscores>_<ts>.md`, immediately read it to get a quick, actionable peek into the validation issues and start triaging and fixing that project's failures concurrently without waiting for the overall validation run to complete.
Expected: initial_validation_report
Depends On: Step 1

### Step 3: remediate-findings [skill: repository-manager-mcp]
Enter remediation loop. Run automated remediation (re-validate failures with `rm_projects_validate(failed_only=true)`), coordinate manual fixes following the strict Error Resolution Policy, and validate targeted projects using the "Next Validation Command" from the report. As new validation sweeps run, continue utilizing dynamic per-project summaries to rapidly triage and fix bugs for completed repositories on-the-fly.
Expected: remediation_loop_completed
Depends On: Step 2

### Step 4: run-regression-sweep [skill: repository-manager-mcp]
Execute the final regression sweep on all repositories (no targeted filtering) and verify that the report shows 0 failures.
Expected: final_regression_sweep_passed
Depends On: Step 3

### Step 5: publish-approved-changes [skill: repository-manager-mcp]
If bumping and pushing was approved, verify that every project is on the `main` branch, then bump and push with `rm_projects_validate(auto_bump=true, auto_push=true)`.
Expected: push_and_publish_results
Depends On: Step 4

<!-- spec:begin -->
## Goal

Agent workflow for validating the workspace using repository-manager MCP tools, fixing issues concurrently across all projects until 0 errors remain, and optionally bumping versions and pushing.

## Steps

1. Clarify the run parameters with the user, deciding whether `rm_projects_validate` runs validate-only or with `auto_bump`.
   - Run: `rm_projects_validate`
   - Verify: The choice is recorded before submitting anything.
2. Submit validation with the `rm_projects_validate` tool, adding `auto_bump=true`, `auto_push=true` and `bump_part` only when requested.
   - Run: `rm_projects_validate`
   - Verify: The response returns a job id.
3. Poll with `rm_projects_validate_status` using `job_id` and inspect `ls ${MERISTEM_WORKSPACE_ROOT}/reports/` for the newest `validation-reports-<ts>` folder.
   - Run: `rm_projects_validate_status`
   - Verify: Per-project `summary_*.md` files appear and triage them while the run continues.
4. Remediate findings with `rm_projects_validate(failed_only=true)` reruns and root-cause fixes.
   - Run: `rm_projects_validate(failed_only=true)`
   - Verify: The failed set shrinks to 0.
5. Run the final regression sweep with `rm_projects_validate` on all repositories with no filtering.
   - Run: `rm_projects_validate`
   - Verify: The report shows 0 failures.
6. When approved, call `rm_projects_validate` with `auto_bump=true` and `auto_push=true` for the bump and the phased push.
   - Run: `rm_projects_validate(auto_bump=true, auto_push=true)`
   - Verify: The push results list every project and that all were on `main` beforehand.

## Outputs

- The push results list every project and that all were on `main` beforehand.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The choice is recorded before submitting anything | Stop, read the output of `rm_projects_validate`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The response returns a job id | Check that `repository-manager-mcp` is configured in the client, reconnect it, and resubmit `rm_projects_validate`. |
| Step 3 fails | The check did not hold: Per-project `summary_*.md` files appear and triage them while the run continues | Stop, read the output of `rm_projects_validate_status`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The failed set shrinks to 0 | Stop, read the output of `rm_projects_validate(failed_only=true)`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: The report shows 0 failures | Read `failed_details`, fix the dependent, rerun with `failed_only=true`, then repeat the full sweep. |
| Step 6 fails | The check did not hold: The push results list every project and that all were on `main` beforehand | List branches with `rm_workspace_list_branches`, ask the user how to proceed, and only then rerun the release. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Validation returns no job id | The repository-manager MCP server is not connected | Check that `repository-manager-mcp` is configured in the client, reconnect it, and resubmit `rm_projects_validate`. |
| Final sweep fails after remediation passed | A fix in one repo regressed a dependent | Read `failed_details`, fix the dependent, rerun with `failed_only=true`, then repeat the full sweep. |
| Push is refused | A project is on a branch other than `main` | List branches with `rm_workspace_list_branches`, ask the user how to proceed, and only then rerun the release. |
| Lint errors silenced with `_` prefixes | Error Resolution Policy was ignored | Revert the renames and fix the root cause, either completing the feature or removing dead code. |

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — user-interaction; Step 1 — submit-validation; Step 2 — monitor-validation; Step 3 — remediate-findings; Step 4 — run-regression-sweep; Step 5 — publish-approved-changes

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
