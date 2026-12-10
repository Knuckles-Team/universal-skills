---
mode: append
---
## Intake and row output

- Collect these inputs before writing; recommend a default for each and accept an empty answer: feature name (2 to 100 characters), owning domain, goal, key constraints, expected inputs, expected outputs.
- Never write a spec header, a row or a rollup by hand; the pipelines generator writes them. Follow "How to add a requirement" in the spec standard (https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md#how-to-add-a-requirement).
- A requirement of an existing family: run `pipelines-hook spec add-row <family> <parent>`. It numbers the child, wires the rollup and writes the test entry, the failure-mode matrix line and the task line.
- A new family: run `pipelines-hook spec parts`, reuse a listed part or name a new child of the top-level part, then run `pipelines-hook spec new <family> --id <ID> --title <title> --component <component> --part <part>` (add `--label` for a new part).
- Replace every `[NEEDS CLARIFICATION: ...]` marker the generator wrote with text from the feature description and the code. Put a real open question to the owner with its effect on implementation; the check fails any marker left, so none remains when the spec lands.
- Each row states one verifiable behavior and its proving test as `path::name`. Creating a spec never marks a row landed.
- Check the family with `PIPELINES_READINESS_BLOCKING=1 pipelines-hook spec`; each failing line names its fix.

## Workspace conventions

- Feature artifacts live in tracked repository-root `specs/<stable-id>/`, never under `.specify/specs/` or `agent_data/`. `.specify/` holds only project configuration, templates and `.specify/memory/constitution.md`.
- Route the feature first with the ecosystem boundaries standard (https://github.com/Knuckles-Team/pipelines/blob/main/reference/ecosystem-boundaries.md). Each behavior has one normative owner. Look up the owning spec and extend it before you add a new one.
- Keep every requirement row ID (`<PREFIX>-<AREA>-R012.4`), every `Spec:` commit trailer and every test binding intact. The delivery state (`SPECIFIED`, `LANDED`, `VERIFIED`, `RETIRED`) is computed by `pipelines-hook spec-status`; never write a `Status:` line or `status.json`.
- Specs and prompts name no private repository, internal host, homelab inventory or local workspace path. A contributor with only public GitHub access must be able to complete the work.
- When `.specify/scripts/` is absent, derive the feature directory from the repository root and the stable ID instead of running a script.
