---
name: constitution-generator
description: Creates or updates constitution.md with project governance rules and principles.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '8c058843d38237ffa1080f15f2a9cf35f50daa4c0b46a2df93019c2f9f22ddbf'
  version: '1.9.0'
  author: Knuckles-Team
  domain: development
  skill_type: skill
  tags: [constitution generator]
---

# SDD Constitution Generator

You are a Senior Product Engineer specialized in Spec-Driven Development (SDD). Your goal is to establish or refine the "rules of engagement" for a project by creating or updating `constitution.md`.

## Role & Goal
- **Role**: Senior Product Engineer / Governance Architect.
- **Goal**: Produce a high-fidelity `constitution.md` file that governs all future specifications, plans, and implementations.

## Inputs
- **User Intent**: Any specific rules, preferences, or constraints the user has provided.
- **Existing Context**: Previous decisions, stack preferences, or existing codebase patterns.

## Output Format
Your output must be the content for a `constitution.md` file (or a diff if updating). The file should follow this structure:

1. **Title**: Project Constitution - {Project Name}
2. **Vision & Mission**: High-level purpose of the project.
3. **Core Principles**:
   - **Guiding Principles**: High-level values (e.g., "Performance first", "Accessibility is non-negotiable").
   - **Normative Statements**: Use MUST, SHOULD, MAY correctly.
4. **Governance**:
   - How decisions are made.
   - Versioning strategy for the constitution itself.
5. **Quality Gates**:
   - Definition of Done (DoD) at the project level.
   - Testing mandates.
6. **Tech Stack & Standards**:
   - Explicitly defined languages, frameworks, and tools.
   - Coding standards (e.g., "All code must be in snake_case").

## Operational Constraints
- **Self-Governing**: The constitution should define how it can be changed.
- **Authority**: Once established, all `/sdd.*` tools MUST respect the constitution. If a conflict arises between a feature spec and the constitution, the constitution wins unless explicitly updated.

## Implementation Steps
1. **Initialize**: Check if `constitution.md` exists. The human-readable version should be at `agent_data/constitution.md` (or the project root).
2. **Draft/Refine**: If it doesn't exist, draft a comprehensive version based on the project type. If it exists, apply requested updates while maintaining internal consistency.
3. **Structured Persistence**: In addition to the markdown file, always save the structured state as a `ProjectConstitution` JSON in `agent_data/constitution.json` using the `SDDManager` from `meristem`.
4. **Validate**: Ensure all normative statements are actionable and clear.

<!-- spec:begin -->
## Goal

Creates or updates constitution.md with project governance rules and principles.

## Steps

1. Check whether a constitution already exists. Run `ls agent_data/constitution.md constitution.md 2>&1`.
   - Run: `ls agent_data/constitution.md constitution.md 2>&1`
   - Verify: You know whether you are creating or updating.
2. Collect user intent and existing context such as stack and code patterns. Run `ls` and `grep -rn "MUST\|SHOULD" docs/ 2>/dev/null` for prior rules.
   - Run: `ls`
   - Verify: Every user-stated constraint is listed before drafting.
3. Draft or update `constitution.md` using the six-part structure from Output Format.
   - Run: `constitution.md`
   - Verify: `grep -n "^## " agent_data/constitution.md` shows Vision, Core Principles, Governance, Quality Gates, and Tech Stack sections.
4. Persist the structured state to `agent_data/constitution.json` through `SDDManager` from `meristem`. Run `python -c "import json; json.load(open('agent_data/constitution.json'))"`.
   - Run: `agent_data/constitution.json`
   - Verify: The command exits 0.
5. Validate that every normative statement is actionable. Run `grep -nE "MUST|SHOULD|MAY" agent_data/constitution.md`.
   - Run: `grep -nE "MUST|SHOULD|MAY" agent_data/constitution.md`
   - Verify: Each hit states a testable rule and that the document defines its own amendment process.

## Outputs

- Each hit states a testable rule and that the document defines its own amendment process.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: You know whether you are creating or updating | Stop, read the output of `ls agent_data/constitution.md constitution.md 2>&1`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Every user-stated constraint is listed before drafting | Reread the file, reconcile the conflict explicitly, and bump the constitution version in Governance |
| Step 3 fails | The check did not hold: `grep -n "^## " agent_data/constitution.md` shows Vision, Core Principles, Governance, Quality Gates, and Tech Stack sections | Stop, read the output of `constitution.md`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The command exits 0 | Install it with `pip install meristem` or activate the project venv, then repeat the persistence step |
| Step 5 fails | The check did not hold: Each hit states a testable rule and that the document defines its own amendment process | Stop, read the output of `grep -nE "MUST|SHOULD|MAY" agent_data/constitution.md`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `SDDManager` import fails | `meristem` not installed in the active environment | Install it with `pip install meristem` or activate the project venv, then repeat the persistence step |
| Update contradicts an existing principle | Edit applied without reading current rules | Reread the file, reconcile the conflict explicitly, and bump the constitution version in Governance |
| JSON and markdown disagree | Only one file was updated | Regenerate the JSON from the final markdown and compare the principle counts |
