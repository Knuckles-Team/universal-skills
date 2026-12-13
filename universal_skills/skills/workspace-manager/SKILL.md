---
name: workspace-manager
description: Bootstraps the exact .specify/ folder layout for 1:1 spec-kit compatibility
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'c704d12ad85fe15ee0b9dbd866b3f732d2cb58dc850c7a65db43b2b853eb112e'
  version: '1.9.0'
  author: Knuckles-Team
  domain: development
  skill_type: skill
  tags: [sdd, bootstrap]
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

<!-- spec:begin -->
## Goal

Bootstraps the exact .specify/ folder layout for 1:1 spec-kit compatibility

## Steps

1. Check whether a spec-kit folder already exists with `ls -d .specify`.
   - Run: `ls -d .specify`
   - Verify: The command reports the folder or "No such file", which decides whether to bootstrap.
2. Create the directory tree with `mkdir -p .specify/memory .specify/specs .specify/templates`.
   - Run: `mkdir -p .specify/memory .specify/specs .specify/templates`
   - Verify: `ls .specify` lists `memory`, `specs` and `templates`.
3. Write a skeleton constitution if missing with `test -f .specify/memory/constitution.md || printf '# Constitution\n' > .specify/memory/constitution.md`.
   - Run: `test -f .specify/memory/constitution.md || printf '# Constitution\n' > .specify/memory/constitution.md`
   - Verify: `ls .specify/memory/constitution.md` lists the file.
4. Optionally copy templates with `cp -n skills/sdd/templates/* .specify/templates/`.
   - Run: `cp -n skills/sdd/templates/* .specify/templates/`
   - Verify: `ls .specify/templates` lists the copied files.
5. Report the created paths.
   - Run: `find .specify -maxdepth 2`
   - Verify: `find .specify -maxdepth 2` matches the summary you output.

## Outputs

- `find .specify -maxdepth 2` matches the summary you output.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The command reports the folder or "No such file", which decides whether to bootstrap | Locate it with `find . -type d -name templates -path '*sdd*'`, copy from there, or skip this optional step. |
| Step 2 fails | The check did not hold: `ls .specify` lists `memory`, `specs` and `templates` | Locate it with `find . -type d -name templates -path '*sdd*'`, copy from there, or skip this optional step. |
| Step 3 fails | The check did not hold: `ls .specify/memory/constitution.md` lists the file | Restore it from version control with `git checkout -- .specify/memory/constitution.md` and keep the `test -f` guard. |
| Step 4 fails | The check did not hold: `ls .specify/templates` lists the copied files | Locate it with `find . -type d -name templates -path '*sdd*'`, copy from there, or skip this optional step. |
| Step 5 fails | The check did not hold: `find .specify -maxdepth 2` matches the summary you output | Stop, read the output of `find .specify -maxdepth 2`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `Permission denied` on `mkdir` | The working directory is read-only or owned by another user | Change to the repository root you own with `cd <repo-root>` and rerun `mkdir -p .specify/memory .specify/specs .specify/templates`. |
| `cp: cannot stat 'skills/sdd/templates/*'` | The templates folder is not at that path | Locate it with `find . -type d -name templates -path '*sdd*'`, copy from there, or skip this optional step. |
| Existing constitution got overwritten | Written without checking for the file | Restore it from version control with `git checkout -- .specify/memory/constitution.md` and keep the `test -f` guard. |
