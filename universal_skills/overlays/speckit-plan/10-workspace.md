---
mode: append
---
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
