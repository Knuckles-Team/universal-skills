---
name: arbora-development
description: >-
  Develop in any Arbora ecosystem repository from public GitHub sources.
  Route ownership, bootstrap source checkouts, and verify repository-owned
  specs across the Arbora core, public frontends, pipelines, finance and
  infrastructure agents, and the organization hub.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '6a9658b43b5e1d1a9c285c9385671992d9e1687dd86e07c55f59d7681db26d18'
  version: '1.9.0'
  domain: development
  skill_type: skill
  tags: [arbora, development, public-contribution]
---

# Arbora ecosystem development

For a contributor or coding agent starting with no ecosystem context, open
the public [organization hub](https://github.com/Knuckles-Team/.github), its
[build-first queue](https://knuckles-team.github.io/.github/build-first.html),
and [contribution guide](https://github.com/Knuckles-Team/.github/blob/main/CONTRIBUTING.md).
The queue links owner-native specs in medulla, connector SDK,
meristem, arbora, WebUI, repository-manager, pipelines,
agent-terminal-ui, emerald-exchange, tunnel-manager, and the hub itself.

The canonical, complete instructions are packaged by
[`arbora`](https://github.com/Knuckles-Team/arbora/blob/main/arbora/skills/arbora-development/SKILL.md).
Read that `SKILL.md` and its
[`bootstrap.md`](https://github.com/Knuckles-Team/arbora/blob/main/arbora/skills/arbora-development/references/bootstrap.md)
from the current public checkout before changing any ecosystem repository.
The Arbora package registers the skill through its
`scion_sdk.connector` entry point; this catalog entry lets a
contributor discover it before installing Arbora.

Use `speckit-specify`, `speckit-plan`, `speckit-tasks`, `speckit-analyze`, `sdd-implementer`, and
`sdd-full-lifecycle` from this public skill kit for the specification and
implementation sequence. The owner repository's spec remains the authority.

Use only the repository-owned `specs/<id>/` and public code/contracts as the
implementation authority. The spec must be self-contained for contributors
without private drafts, inventory, credentials, or a live deployment.

## Spec-driven flow

Run this before any code. Full table and gates: the Spec-driven development section of `AGENTS.md` and the [spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md).

1. Read `.specify/memory/constitution.md`; create it from `.specify/templates/constitution-template.md` if absent (`speckit-constitution`).
2. Specify the feature: `speckit-specify` gathers the inputs and writes `specs/<stable-id>/spec.md` and `requirements.md`.
3. Clarify: resolve every `[NEEDS CLARIFICATION: ...]` marker (`speckit-clarify`).
4. Plan: `plan.md` from `.specify/templates/plan-template.md`, including Build contract, Production caller chain and Cross-repo seams (`speckit-plan`).
5. Tasks: `tasks.md` lines `- [ ] T001 [P] [US1] <ROW-ID> ...` (`speckit-tasks`).
6. Analyze: fix the gaps and fill `checklists/requirements.md` (`speckit-analyze`).
7. Implement and land with the delivery contract in this skill (`speckit-implement`); release through pipelines `releases/*.yml` bundles.

Never write code for a row that is not SPECIFIED. Feature directories use the stable spec ID, never a numbered prefix. The state is computed from rows, `Spec:` trailers and test bindings; never write `status.json` or a `Status:` line.

---

<!-- spec:begin -->
## Goal

Develop in any Arbora ecosystem repository from public GitHub sources.

## Steps

1. Read the owning repository's constitution with `cat .specify/memory/constitution.md`.
   - Run: `cat .specify/memory/constitution.md`
   - Verify: Verify that the file exists, otherwise create it with `speckit-constitution`.
2. Locate the feature's spec with `ls specs/`.
   - Run: `ls specs/`
   - Verify: Verify that a `specs/<stable-id>/spec.md` and `requirements.md` exist for the row, otherwise run the flow below starting at `speckit-specify`.
3. Create an isolated worktree with `git worktree add <path> -b <branch> origin/main`.
   - Run: `git worktree add <path> -b <branch> origin/main`
   - Verify: Verify that `git -C <path> branch --show-current` prints the new branch.
4. Run the repo pre-commit on your implementation of the row with `uvx --from pre-commit==4.6.0 pre-commit run --files $(git diff --name-only origin/main...HEAD)`.
   - Run: `uvx --from pre-commit==4.6.0 pre-commit run --files $(git diff --name-only origin/main...HEAD)`
   - Verify: Verify that every hook passes.
5. Commit with a `Spec:` trailer and open the PR with `gh pr create`.
   - Run: `Spec:`
   - Verify: Verify that `gh pr view --json url,state` shows the PR open.
6. Enable landing with `gh pr merge --auto --merge`.
   - Run: `gh pr merge --auto --merge`
   - Verify: Verify that `gh pr checks` shows the fast PR subset passing.

## Outputs

- Verify that `gh pr checks` shows the fast PR subset passing.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the file exists, otherwise create it with `speckit-constitution` | Stop, read the output of `cat .specify/memory/constitution.md`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Verify that a `specs/<stable-id>/spec.md` and `requirements.md` exist for the row, otherwise run the flow below starting at `speckit-specify` | Stop coding and run `speckit-specify` then `speckit-plan` and `speckit-tasks` so the row exists in `specs/`. |
| Step 3 fails | The check did not hold: Verify that `git -C <path> branch --show-current` prints the new branch | Run `git merge origin/main` in the worktree, resolve conflicts additively and push. |
| Step 4 fails | The check did not hold: Verify that every hook passes | Run `git merge origin/main` in the worktree, resolve conflicts additively and push. |
| Step 5 fails | The check did not hold: Verify that `gh pr view --json url,state` shows the PR open | Stop, read the output of `Spec:`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: Verify that `gh pr checks` shows the fast PR subset passing | Stop, read the output of `gh pr merge --auto --merge`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| No spec directory for the feature | Work started before specification | Stop coding and run `speckit-specify` then `speckit-plan` and `speckit-tasks` so the row exists in `specs/`. |
| Pre-commit fails on changed files | Style, type or gate violation | Fix the code itself without `noqa` or `type: ignore`, then re-run pre-commit on the same file list. |
| PR goes DIRTY | `origin/main` moved | Run `git merge origin/main` in the worktree, resolve conflicts additively and push. |
| Row still not delivered after merge | No production caller or test binding | Wire the row to its production entry point and bind the test to the row ID, then push a follow-up commit. |

## Delivery contract

Specs are already designed. The work is implementation.

**A row is delivered when**
- its behaviour is fully implemented, as the row says;
- it is wired to its production entry point (a production caller exists outside the new code and its tests);
- every test level its test-spec names passes;
- the tests are bound to the row;
- the gates verify it.

There is no time limit, no size limit per agent or per change, and no rule about how many agents deliver a row.

**Recommendations (optional)**
- Group rows that share an entry point into one bundle and deliver bundles in dependency order, producer first. Split a requirement into `<ID>.<n>` children when it names more than 2 code roots or is cross-repo; the destination repository copies a behaviour first, then the source switches importers and deletes.
- Net-new work can be sliced: `.1` typed model plus validation and refusal tests, `.2` the one entry point that uses it, `.3`+ each further behaviour.
- Trust the orchestrator's evidence and ID list rather than re-verifying it.
- Run the targeted tests for the change; leave the full suite to the main-branch gates.
- Open PRs can land together as a merge train, built with the orchestrator's merge-train tool.
- Report the PR URL, requirement IDs, test result, and any `ID:<main sha>` proof for rows already on main.

**Before every push**
- Work in a real `git worktree add` from `origin/main`. Never edit a shared checkout, never `git stash`, never `git add -A`, never force-push.
- Run the repo's own pre-commit on the changed files: `uvx --from pre-commit==4.6.0 pre-commit run --files $(git diff --name-only origin/main...HEAD)`. Fix every failure. No `noqa`, `type: ignore`, skip, xfail or whitelist entries to pass a gate.

**Landing**
- Mechanical conflicts (generated files, Markdown) are resolved by the merge-train tool. Real conflicts are additive in most cases and are resolved, not deferred.
- Full CI on main catches what the pull-request subset missed; regressions are fixed forward.
- Landing in this repo: `gh pr merge --auto --merge` when the PR opens. The required checks are the fast PR subset. If the PR goes DIRTY, merge `origin/main` into it and push.

## Delivery practice

Follow the [delivery practice reference](https://github.com/Knuckles-Team/pipelines/blob/main/reference/delivery-practice.md) for waiting, branches, merge holds, worktree safety and verification. The [constitution](https://github.com/Knuckles-Team/pipelines/blob/main/.specify/memory/constitution.md) holds the binding articles: XXVIII (merges and releases), XXIX (checks tell the truth), XVIII (landed means reachable), XXV (small units) and XXXII (written text is self-evident: every pull request, review or issue comment and commit message states what changed, why, the behaviour impact and how it was verified, in plain words, with no hostname, private domain, local path, internal tool, private repository, workflow jargon or private handoff pointer, and every spec row ID beside its one-line meaning).

For structural refactors, follow the `codebase-untangle` skill.

## Release

Release process: article XXXV of the [organization constitution](https://github.com/Knuckles-Team/pipelines/blob/main/.specify/memory/constitution.md) and the [release process](https://github.com/Knuckles-Team/pipelines/blob/main/reference/release-process.md) are the one statement. Build on our own build hosts, smoke the sealed files in a Kubernetes prerelease, take the owner's sign-off, and publish only the files whose sha256 the evidence lists. What differs for Arbora: one release publishes the wheel and the source distribution of one package, and the release-qualification runbook runs on the candidate before sign-off.
