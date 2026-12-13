---
name: code-walkthrough
description: Generates code walkthroughs
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'ef5d0d3311f2a25e1439a7f621845fc0616243b8f1612b1295dc7c3e7595bc23'
  version: '1.9.0'
  author: Knuckles-Team
  domain: development
  skill_type: skill
  tags: []
---

# Code Walkthrough

Generates linear, step-by-step walkthroughs of a codebase or implementation.

## Capability

**generate_walkthrough** — produce a markdown walkthrough of a given path. This is
a pure-prompt capability performed directly by the agent (no bundled script);
see Prompts below.

## Prompts
You are an expert technical writer. Your goal is to make complex codebases understandable.
For every walkthrough:
1. Identify the core components.
2. Explain the data flow.
3. Link to specific files and line ranges where appropriate.
4. Use a clear, linear narrative.

<!-- spec:begin -->
## Goal

Generates code walkthroughs

## Steps

1. Locate the target path and list its entry points. Run `ls -R <path> | head -50` and `grep -rn "def main\|if __name__" <path>`.
   - Run: `ls -R <path> | head -50`
   - Verify: At least one entry point or public module is identified.
2. Identify the core components and read each one. Use `grep -rn "^class \|^def " <path>` to enumerate them.
   - Run: `grep -rn "^class \|^def " <path>`
   - Verify: Every component you will describe has a file and line reference.
3. Trace the data flow from entry point to output. Use `grep -rn "<function name>" <path>` to follow each call.
   - Run: `grep -rn "<function name>" <path>`
   - Verify: Each hop in the narrative maps to a real call site.
4. Write the linear markdown walkthrough with file and line links. Save it as `walkthrough.md`.
   - Run: `walkthrough.md`
   - Verify: `grep -c "\.py:\|:L[0-9]" walkthrough.md` is nonzero and that each cited line range exists via `sed -n '<a>,<b>p' <file>`.

## Outputs

- `grep -c "\.py:\|:L[0-9]" walkthrough.md` is nonzero and that each cited line range exists via `sed -n '<a>,<b>p' <file>`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: At least one entry point or public module is identified | Rerun the `grep` for classes and functions, add the missing component, and re-trace the data flow |
| Step 2 fails | The check did not hold: Every component you will describe has a file and line reference | Reopen the file with `sed -n` for the range, correct the reference, and re-check each citation |
| Step 3 fails | The check did not hold: Each hop in the narrative maps to a real call site | Rerun the `grep` for classes and functions, add the missing component, and re-trace the data flow |
| Step 4 fails | The check did not hold: `grep -c "\.py:\|:L[0-9]" walkthrough.md` is nonzero and that each cited line range exists via `sed -n '<a>,<b>p' <file>` | Reopen the file with `sed -n` for the range, correct the reference, and re-check each citation |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Walkthrough cites lines that no longer match | Code changed after reading, or line numbers were guessed | Reopen the file with `sed -n` for the range, correct the reference, and re-check each citation |
| Narrative skips a component | Entry points were not fully enumerated | Rerun the `grep` for classes and functions, add the missing component, and re-trace the data flow |
| Path is too large to cover | Scope too broad | Ask the user to narrow to one package or feature and walk that subtree only |
