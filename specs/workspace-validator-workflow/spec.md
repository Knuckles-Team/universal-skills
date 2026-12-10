# US-WORKSPACE-VALIDATOR-WORKFLOW — Validate all projects, fix errors, and optionally bump/push

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/workspace-validator-workflow/`
Part: skills.library — Skill library
Depends-on: repository-manager-mcp (tools).
Code: `tests/test_workspace_validator_workflow.py`

## User Scanners & Testing

### User Story 1 - Validate projects, fix errors concurrently, optionally bump and push (Priority: P1)

An operator needs an autonomous workflow for systematically validating all projects in the workspace, reviewing and fixing identified issues concurrently, and optionally bumping versions and pushing updates.

**Acceptance Scanners**.

1. **Given** a workspace to validate, ** When** the operator loads workspace-validator-workflow, ** Then** it clarifies with the user (run parameters: validate only, or validate + phased bump + phased push), submits validation (submit-validation with rm_projects_validate, job_id returned), monitors validation (monitor-validation polls rm_projects_validate_status, initial_validation_report returned), remediates findings (remediate-findings: automated remediation, manual fixes following Error Resolution Policy, remediation_loop_completed), and runs regression sweep (run-regression-sweep, 0 failures in final report).

## User Scanners & Testing

### Error Resolution Policy

The workflow MUST follow these rules:
1. NEVER prefix variables with underscore (`_`) to silence linting errors.
2. Always determine root cause for every error.
3. Fix the real problem — don't rename unused variables.
4. Troubleshoot ALL errors at their root cause.

### Edge Cases

- Validation fails: retry with different parameters.
- Remediation fails: fix and re-validate.
- Regression sweep fails: fix remaining errors and re-run.

## Requirements

- **FR-001**: The workflow invokes five steps: clarify, submit, monitor, remediate, regression. Rows: `US-WORKSPACE-VALIDATOR-WORKFLOW-R001`, `US-WORKSPACE-VALIDATOR-WORKFLOW-R001.1` to `.5`.
- **FR-002**: The workflow enforces the Error Resolution Policy (no underscore prefix, root cause analysis, fix the real problem). Rows: `US-WORKSPACE-VALIDATOR-WORKFLOW-R002`.
- **FR-003**: The workflow optionally supports phased bump and push. Rows: `US-WORKSPACE-VALIDATOR-WORKFLOW-R003`.

## Success Criteria

- **SC-001**: The workflow clarifies, submits, monitors, remediates, and regresses. Rows: `US-WORKSPACE-VALIDATOR-WORKFLOW-R001.1` through `.5`.
- **SC-002**: Error Resolution Policy is enforced throughout. Rows: `US-WORKSPACE-VALIDATOR-WORKFLOW-R002`.

## Assumptions

- repository-manager-mcp is accessible.
- The workspace contains projects to validate.

## Why a new spec

No spec owns the workspace-validator-workflow skill that validates and fixes all workspace projects.

## Scope and interfaces

In scope: the workspace-validator-workflow skill and its five steps.

Out of scope: the individual projects, the repository-manager-mcp, and the version bump logic.
