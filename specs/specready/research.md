# US-SPECREADY — Research

## Grounding

- Generator: pipelines `pipelines_hooks/specs/scaffold.py:1` writes spec headers, rows and rollups for `PIPE-READINESS-R006`; the specify and tasks overlays call it.
- Requirement source: pipelines `reference/spec-standard.md:316` names the `spec-red-team` skill for readiness step 9, which `PIPE-READINESS-R001.7` gates.
- Cross-repo row: `PIPE-READINESS-R001` is the gate these skills teach. Its research (pipelines `specs/spec-readiness/research.md:13`) names this spec as the skill owner.
- Entry point: `pyproject.toml:144` declares the `scion_sdk.connector` entry point that exposes the skills tree.
- Skill compiler: `scripts/compile_skill_spec.py:38` (`planned_files`) compiles `skill.spec.yml` into `SKILL.md`, owned by `US-CONTENT-R009`.
- Overlay merge: `scripts/sync_upstream_skills.py:368` (`apply_overlays`) merges the `speckit-plan` overlay, owned by `US-CONTENT-R002.5`.
- Drift check: `scripts/sync_upstream_skills.py:524` (`check_source`) fails a rendered skill that differs from its overlay, owned by `US-CONTENT-R002.7`.
- Existing overlay: `universal_skills/overlays/speckit-plan/10-workspace.md:18` held the optional-artifacts rule for `research.md`.
- Vendored spec skills: `US-CONTENT-R002.9` vendors the eight spec-kit skills and retires the older spec skills.
- Budgets: `.pre-commit-config.yaml:137` runs `check-skill-budgets`, owned by `US-CONTENT-R011.1`.
- Flow table: `AGENTS.md:27` lists the review step beside the other spec-kit steps.
- Store: none; `universal_skills/skills/spec-red-team/SKILL.md:1` is static text.

## Assumptions

- A-1: The vendored spec-kit skills are the only spec authoring skills. Status: resolved-by-fact `tests/test_upstream_sources.py:320`. Decision: `US-CONTENT-R002.9` retired the older skills, so this spec extends a spec-kit skill.
- A-2: An existing spec skill already states the readiness formula. Status: resolved-by-fact `universal_skills/overlays/speckit-plan/10-workspace.md:18`. Decision: none did, and the plan overlay said `research.md` exists only with unknowns, so `US-SPECREADY-R002` extends that overlay.
- A-3: Authoring guidance needs its own skill. Status: decided D-1. Decision: no, it extends `speckit-plan`, because plan is the step that writes `research.md`.
- A-4: The reviewer must be a different agent. Status: resolved-by-fact `reference/spec-standard.md:316` (pipelines). Decision: the skill stops at step 1 when the reader is the author.

## Gap sweep

- crud: US-SPECREADY-R001
- consumers: US-SPECREADY-R002
- config: n/a: the skills add no setting; the gate switch belongs to pipelines
- docs: US-SPECREADY-R001
- observability: n/a: skill text emits no trace event or metric; the gate output is the signal
- security-privacy: n/a: the skill text holds no private data and the public-text attack checks specs for it
- performance: n/a: the description stays under 400 characters and the body under 500 lines
- deploy: n/a: the skill ships in the existing package through the existing entry point
- non-goals: n/a: these skills do not judge readiness automatically; the gate is `PIPE-READINESS` in pipelines

## Contradictions

- same-repo: C-1, C-2, C-4
- cross-repo-index: C-3; `US-SPECREADY-` is a new prefix with no clash in the index
- constitution: none found; R-I holds because `spec-red-team` does one job
- ecosystem-boundaries: none found; universal-skills owns skill content and pipelines owns the gate
- C-1: The `speckit-plan` overlay said `research.md` exists only when Phase 0 lists unknowns, against the standard. Resolution: resolved US-SPECREADY-R002
- C-2: `US-SPECKIT-PLAN` describes the `speckit-plan` skill, and `US-SPECREADY-R002` adds a section to it. Resolution: decided D-2 (the readiness section is the only shared part)
- C-3: The pipelines spec cites only `US-SPECREADY-R001` for both skills, but `US-SPECREADY-R002` owns the authoring skill. Resolution: decided D-3 (pipelines adds the R002 cite)
- C-4: This repository runs no `spec` or `spec-standard` hook in pre-commit or CI. So no automatic gate checks this spec. Resolution: decided D-4 (the reviewer runs the gate by hand)

## Alternatives

- A separate authoring skill for the formula. Rejected: it duplicates the plan step, and the anti-sprawl rule says extend first.
- Folding the review into `speckit-analyze`. Rejected: analysis runs as the author, and step 9 needs a different reviewer.
- A review checklist file in each spec. Rejected: the standard keeps the review in `research.md` `## Review`.

## Decisions

- D-1: The readiness authoring formula lives in the `speckit-plan` overlay, not in a new skill.
- D-2: `US-SPECREADY-R002` owns only the readiness section of the overlay. `US-CONTENT-R002.9` makes the overlay the home of repository extensions. `US-SPECKIT-PLAN` has no `requirements.md`, so its row IDs do not resolve. It keeps the rest of the skill as narrative.
- D-3: This spec keeps one row per skill change. The pipelines spec should cite `US-SPECREADY-R002` for the authoring skill. That edit belongs to pipelines.
- D-4: Step 7 of `spec-red-team` runs `pipelines-hook spec-standard` by hand, as the standard names it. Wiring the `spec` hook into this repository is a separate gate change.
- D-5: The `speckit-specify` and `speckit-tasks` overlays call the pipelines generator (`PIPE-READINESS-R006.1`, `PIPE-READINESS-R006.2`) and no longer describe the header or row format. The format then has one owner, and a skill cannot drift from the gates.

## Review

- Author: the authoring agent
- Reviewer: independent review agent (spec-red-team)
- R-1: The skill lists six attacks, but the row, SC-001, plan and test-spec said five. The bound test checks five attacks and three scopes. Closed by: US-SPECREADY-R001
- R-2: The row gave the closure format with a comma, unlike the skill's `R-n: <finding>. Closed by:` lines. Closed by: US-SPECREADY-R001
- R-3: The caller chain named a skill as the installer, not the `install-universal` command. Depends omitted the compile row. Closed by: US-SPECREADY-R001
- R-4: The retry cell said a rerun appends only new `R-n` lines. The skill states no such rule. Closed by: US-SPECREADY-R001
- R-5: The missing-dependency cell ignored that step 5 needs `pipelines-hook spec-id-index`. Closed by: US-SPECREADY-R001
- R-6: The rollback cell left out the `AGENTS.md` flow row that the bound test asserts. Closed by: US-SPECREADY-R001
- R-7: The spec assumed every repository runs the readiness gate. This repository wires no `spec` hook. Closed by: decided D-4
- R-8: Grounding said the row `PIPE-READINESS-R001` cites this spec. Only the pipelines research does, and it names R001 for both skills. Closed by: decided D-3
- R-9: C-2 leaned on `US-SPECKIT-PLAN` rows that do not resolve. `US-CONTENT-R002.9` governs the overlay. Closed by: decided D-2
- R-10: A-1 cited a private task brief, and its statement contradicted its decision. Closed by: US-SPECREADY-R002
- R-11: Rows, scenarios, edge cases and test-spec lines held sentences over 20 words. Closed by: US-SPECREADY-R001
- R-12: The R002 Outcome joined two outcomes with "and". Closed by: US-SPECREADY-R002
- R-13: (reviewer: adversarial reviewer for the how-to change) the specify step let up to 3 `[NEEDS CLARIFICATION]` markers stay, yet the pipelines check fails every marker left. The overlay now says an open question goes to the owner and no marker remains at landing. Closed by: US-SPECREADY-R003
- R-14: `US-SPECREADY-R003` was checked against the generator: the commands, the `spec parts` listing and the task-line note match the pipelines code. The skill's row and header format text is gone, so no second owner remains. Closed by: decided D-5
