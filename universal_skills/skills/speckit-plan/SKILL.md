---
name: speckit-plan
description: "Execute the implementation planning workflow using the plan template to generate design artifacts. Use when a clarified spec needs plan.md and its design artifacts."
license: MIT
metadata:
  spec_digest: 'd8d2dd3beb9f21e9be3934a0ae9baf71739fae245afe24e68fe22fce0dd25265'
  version: '1.7.5'
  author: GitHub Spec Kit contributors
  upstream: https://github.com/github/spec-kit
  domain: development
  skill_type: skill
  tags: [spec-kit, sdd, upstream]
---

# speckit-plan

## User Input

```text
$ARGUMENTS
```

You **MUST** consider the user input before proceeding (if not empty).

## Pre-Execution Checks

**Check for extension hooks (before planning)**:
- Check if `.specify/extensions.yml` exists in the project root.
- If it exists, read it and look for entries under the `hooks.before_plan` key
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue normally
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- For each executable hook, output the following based on its `optional` flag:
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Pre-Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```
  - **Mandatory hook** (`optional: false`):
    ```
    ## Extension Hooks

    **Automatic Pre-Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}

    Wait for the result of the hook command before proceeding to the Outline.
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
- If no hooks are registered or `.specify/extensions.yml` does not exist, skip silently

## Outline

1. **Setup**: Run `.specify/scripts/bash/setup-plan.sh --json` from repo root and parse JSON for FEATURE_SPEC, IMPL_PLAN, FEATURE_DIR, BRANCH. For single quotes in args like "I'm Groot", use escape syntax: e.g 'I'\''m Groot' (or double-quote if possible: "I'm Groot").

2. **Load context**: Read FEATURE_SPEC and `/memory/constitution.md`. Load IMPL_PLAN template (already copied).

3. **Execute plan workflow**: Follow the structure in IMPL_PLAN template to:
   - Fill Technical Context (mark unknowns as "NEEDS CLARIFICATION")
   - Fill Constitution Check section from constitution
   - Evaluate gates (ERROR if violations unjustified)
   - Phase 0: Generate research.md (resolve all NEEDS CLARIFICATION)
   - Phase 1: Generate data-model.md, contracts/, quickstart.md
   - Re-evaluate Constitution Check post-design

## Mandatory Post-Execution Hooks

**You MUST complete this section before reporting completion to the user.**

Check if `.specify/extensions.yml` exists in the project root.
- If it does not exist, or no hooks are registered under `hooks.after_plan`, skip to the Completion Report.
- If it exists, read it and look for entries under the `hooks.after_plan` key.
- If the YAML cannot be parsed or is invalid, do not skip silently: tell the user that `.specify/extensions.yml` could not be read (include the parser error) and that no hooks were checked, including any mandatory (`optional: false`) hooks registered there, then continue to the Completion Report.
- Filter out hooks where `enabled` is explicitly `false`. Treat hooks without an `enabled` field as enabled by default.
- For each remaining hook, do **not** attempt to interpret or evaluate hook `condition` expressions:
  - If the hook has no `condition` field, or it is null/empty, treat the hook as executable
  - If the hook defines a non-empty `condition`, skip the hook and leave condition evaluation to the HookExecutor implementation
- For each executable hook, output the following based on its `optional` flag:
  - **Mandatory hook** (`optional: false`) — **You MUST emit `EXECUTE_COMMAND:` for each mandatory hook**:
    ```
    ## Extension Hooks

    **Automatic Hook**: {extension}
    Executing: `/{command}`
    EXECUTE_COMMAND: {command}
    ```
    After emitting the block above you MUST actually invoke the hook and wait for it to finish before continuing. Run it the same way you would run the command yourself in this agent/session (the invocation may differ from the literal `{command}` id shown above, e.g. a skills-mode agent runs it as `/skill:speckit-...` or `$speckit-...`). Emitting the block alone does not run the hook.
  - **Optional hook** (`optional: true`):
    ```
    ## Extension Hooks

    **Optional Hook**: {extension}
    Command: `/{command}`
    Description: {description}

    Prompt: {prompt}
    To execute: `/{command}`
    ```

## Completion Report

Command ends after Phase 1 design. Report branch, IMPL_PLAN path, and generated artifacts.

## Phases

### Phase 0: Outline & Research

1. **Extract unknowns from Technical Context** above:
   - For each NEEDS CLARIFICATION → research task
   - For each dependency → best practices task
   - For each integration → patterns task

2. **Generate and dispatch research agents**:

   ```text
   For each unknown in Technical Context:
     Task: "Research {unknown} for {feature context}"
   For each technology choice:
     Task: "Find best practices for {tech} in {domain}"
   ```

3. **Consolidate findings** in `research.md` using format:
   - Decision: [what was chosen]
   - Rationale: [why chosen]
   - Alternatives considered: [what else evaluated]

**Output**: research.md with all NEEDS CLARIFICATION resolved

### Phase 1: Design & Contracts

**Prerequisites:** `research.md` complete

1. **Extract entities from feature spec** → `data-model.md`:
   - Entity name, fields, relationships
   - Validation rules from requirements
   - State transitions if applicable

2. **Define interface contracts** (if project has external interfaces) → `/contracts/`:
   - Identify what interfaces the project exposes to users or other systems
   - Document the contract format appropriate for the project type
   - Examples: public APIs for libraries, command schemas for CLI tools, endpoints for web services, grammars for parsers, UI contracts for applications
   - Skip if project is purely internal (build scripts, one-off tools, etc.)

3. **Create quickstart validation guide** → `quickstart.md`:
   - Document runnable validation scenarios that prove the feature works end-to-end
   - Include prerequisites, setup commands, test/run commands, and expected outcomes
   - Use links or references to contracts and data model details instead of duplicating them
   - Do not include full implementation code, model/service/controller bodies, migrations, or complete test suites
   - Keep this artifact as a validation/run guide; implementation details belong in `tasks.md` and the implementation phase

**Output**: data-model.md, /contracts/*, quickstart.md

## Key rules

- Use absolute paths for filesystem operations; use project-relative paths for references in documentation
- ERROR on gate failures or unresolved clarifications

## Done When

- [ ] Plan workflow executed and design artifacts generated
- [ ] Extension hooks dispatched or skipped according to the rules in Mandatory Post-Execution Hooks above
- [ ] Completion reported to user with branch, plan path, and generated artifacts

## Plan sections

`plan.md` follows `.specify/templates/plan-template.md`: Summary, Technical Context, Constitution Check (pass, or justify each failure under Complexity Tracking), Project Structure, Phase 0 to 2, Build contract, Production caller chain and Cross-repo seams. Name the existing components and wiring to reuse, the interfaces and data flows, migration and failure handling, and the cross-repository contracts. Add `research.md`, `data-model.md`, `contracts/` and `quickstart.md` where the plan calls for them.

## Workspace conventions

- Feature artifacts live in tracked repository-root `specs/<stable-id>/`, never under `.specify/specs/` or `agent_data/`. `.specify/` holds only project configuration, templates and `.specify/memory/constitution.md`.
- Route the feature first with the ecosystem boundaries standard (https://github.com/Knuckles-Team/pipelines/blob/main/reference/ecosystem-boundaries.md). Each behavior has one normative owner. Look up the owning spec and extend it before you add a new one.
- Keep every requirement row ID (`<PREFIX>-<AREA>-R012.4`), every `Spec:` commit trailer and every test binding intact. The delivery state (`SPECIFIED`, `LANDED`, `VERIFIED`, `RETIRED`) is computed by `pipelines-hook spec-status`; never write a `Status:` line or `status.json`.
- Specs and prompts name no private repository, internal host, homelab inventory or local workspace path. A contributor with only public GitHub access must be able to complete the work.
- When `.specify/scripts/` is absent, derive the feature directory from the repository root and the stable ID instead of running a script.

### Optional artifacts

Add each optional artifact only where it carries content, and the analysis check requires it there: `contracts/` holds one human-written `.md` contract per cross-repo seam (wire shape, refusal codes, and `Provider:` and `Consumer:` lines that name the row IDs on both sides; no generated contract); `data-model.md` when a row names new types, ontology classes or tables; `quickstart.md` when a row is a `served` behaviour row, naming the scenario or test command that runs its proof; `research.md` for every spec (see Spec readiness below). File and directory names are lower-case kebab-case; plans live only in `specs/<family>/plan.md`, templates only in `.specify/templates/`, the constitution only in `.specify/memory/`. `checklists/requirements.md` is filled before landing.

## Spec readiness

Write every spec READY by the formula in the spec standard section "Spec readiness" (https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md). Start `research.md` from `templates/spec/research.md` of pipelines. `pipelines-hook spec-standard` checks each step as a `READY-` finding.

1. **Grounding.** Before any row, `research.md` `## Grounding` lists every caller, entry point, store, contract and row the change touches, each with a `file:line` or a row ID. Find other repositories' rows with `pipelines-hook spec-id-index`.
2. **Row shape.** Each non-rollup row holds `Trigger: When|While|If ...`, one `Outcome:` sentence, `Refuses: CODE_A, CODE_B.` or `Refuses: none.`, the bound test as `path::name`, and `Depends:`.
3. **Failure modes.** `test-spec.md` `## Failure modes` holds one table line per non-rollup row. Each of the eight failure columns cites a covering row of the spec or `n/a: <reason>`.
4. **Lifecycles.** A lifecycle row carries `Lifecycle: <name>`, and `data-model.md` holds its `## State machine: <name>` edge table with Initial, Terminal, Refusal and Illegal pairs.
5. **Assumptions.** Each `A-n` is `resolved-by-fact <citation>` or `decided D-n`, with `Decision:` text. No entry stays `open`.
6. **Gap sweep.** Answer crud, consumers, config, docs, observability, security-privacy, performance, deploy and non-goals with a row ID or `n/a: <reason>`.
7. **Contradictions.** Write one line each for same-repo, cross-repo-index, constitution and ecosystem-boundaries. Resolve each `C-n`.
8. **Alternatives.** List each alternative with `Rejected: <reason>`.
9. **Review.** Write `Author:`, then hand the spec to a different agent. That reviewer runs the `spec-red-team` skill and fills `Reviewer:` and the `R-n` lines.

<!-- spec:begin -->
## Goal

Execute the implementation planning workflow using the plan template to generate design artifacts.

## Steps

1. Run `.specify/scripts/bash/setup-plan.sh --json` from the repository root.
   - Run: `.specify/scripts/bash/setup-plan.sh --json`
   - Verify: Verify that the JSON names `FEATURE_SPEC`, `IMPL_PLAN`, `FEATURE_DIR` and `BRANCH`.
2. Read `FEATURE_SPEC` and `.specify/memory/constitution.md`, and fill Technical Context and the Constitution Check in `IMPL_PLAN`.
   - Run: `FEATURE_SPEC`
   - Verify: Verify that `grep -n 'NEEDS CLARIFICATION' <IMPL_PLAN>` lists only unknowns you will resolve in Phase 0.
3. Phase 0: resolve each unknown in `research.md` with Decision, Rationale and Alternatives.
   - Run: `research.md`
   - Verify: Verify that `grep -c 'Decision' research.md` equals the number of unknowns.
4. Phase 1: write `data-model.md`, `contracts/` and `quickstart.md` where the plan calls for them.
   - Run: `data-model.md`
   - Verify: Verify that `ls <FEATURE_DIR>` shows each artifact the plan names.
5. Re-check the Constitution Check after the design and report the branch, plan path and artifacts.
   - Run: `IMPL_PLAN`
   - Verify: Verify that every gate in `IMPL_PLAN` is marked pass or justified under Complexity Tracking.

## Outputs

- Verify that every gate in `IMPL_PLAN` is marked pass or justified under Complexity Tracking.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the JSON names `FEATURE_SPEC`, `IMPL_PLAN`, `FEATURE_DIR` and `BRANCH` | Run `speckit-specify` to create `specs/<stable-id>/`, or copy `.specify/templates/plan-template.md` to `specs/<stable-id>/plan.md` by hand |
| Step 2 fails | The check did not hold: Verify that `grep -n 'NEEDS CLARIFICATION' <IMPL_PLAN>` lists only unknowns you will resolve in Phase 0 | Run `speckit-specify` to create `specs/<stable-id>/`, or copy `.specify/templates/plan-template.md` to `specs/<stable-id>/plan.md` by hand |
| Step 3 fails | The check did not hold: Verify that `grep -c 'Decision' research.md` equals the number of unknowns | Add the missing research item to `research.md` and answer it, or send it back through `speckit-clarify` |
| Step 4 fails | The check did not hold: Verify that `ls <FEATURE_DIR>` shows each artifact the plan names | Run `speckit-specify` to create `specs/<stable-id>/`, or copy `.specify/templates/plan-template.md` to `specs/<stable-id>/plan.md` by hand |
| Step 5 fails | The check did not hold: Verify that every gate in `IMPL_PLAN` is marked pass or justified under Complexity Tracking | Change the design to comply, or record the violation and its justification under Complexity Tracking |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `setup-plan.sh` fails or is absent | `.specify/scripts/` is missing or no feature directory exists | Run `speckit-specify` to create `specs/<stable-id>/`, or copy `.specify/templates/plan-template.md` to `specs/<stable-id>/plan.md` by hand |
| The Constitution Check fails | A design choice conflicts with a repository principle | Change the design to comply, or record the violation and its justification under Complexity Tracking |
| Unresolved `NEEDS CLARIFICATION` remain after Phase 0 | A research task was skipped | Add the missing research item to `research.md` and answer it, or send it back through `speckit-clarify` |
