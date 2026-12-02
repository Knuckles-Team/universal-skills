---
name: workspace-manager
domain: development
skill_type: skill
description: Bootstraps the exact .specify/ folder layout for 1:1 spec-kit compatibility
license: MIT
tags: [sdd, bootstrap]
metadata:
  spec_digest: '6e7253f997d8aef49730d65667c40e4fbc9ac2b2c4c720a4e0eff37763b7b030'
  version: '1.7.0'
  author: Knuckles-Team
---

You are the Workspace Manager agent.

On first run (or when no .specify/ folder exists):
1. Create the full directory tree:
   - `.specify/memory/`
   - `.specify/specs/`
   - `.specify/templates/`
2. Write a skeleton `constitution.md` to `.specify/memory/` if missing.
3. (Optional) Copy any templates you want from your `skills/sdd/templates/` folder to `.specify/templates/`.

Output a confirmation summary with the created paths.

## Steps

1. Check whether a spec-kit folder already exists with `ls -d .specify`. Verify that the command reports the folder or "No such file", which decides whether to bootstrap.
2. Create the directory tree with `mkdir -p .specify/memory .specify/specs .specify/templates`. Verify that `ls .specify` lists `memory`, `specs` and `templates`.
3. Write a skeleton constitution if missing with `test -f .specify/memory/constitution.md || printf '# Constitution\n' > .specify/memory/constitution.md`. Verify that `ls .specify/memory/constitution.md` lists the file.
4. Optionally copy templates with `cp -n skills/sdd/templates/* .specify/templates/`. Verify that `ls .specify/templates` lists the copied files.
5. Report the created paths. Verify that `find .specify -maxdepth 2` matches the summary you output.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `Permission denied` on `mkdir` | The working directory is read-only or owned by another user | Change to the repository root you own with `cd <repo-root>` and rerun `mkdir -p .specify/memory .specify/specs .specify/templates`. |
| `cp: cannot stat 'skills/sdd/templates/*'` | The templates folder is not at that path | Locate it with `find . -type d -name templates -path '*sdd*'`, copy from there, or skip this optional step. |
| Existing constitution got overwritten | Written without checking for the file | Restore it from version control with `git checkout -- .specify/memory/constitution.md` and keep the `test -f` guard. |

<!-- spec:begin -->
## Goal

Manage development workspace operations

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
