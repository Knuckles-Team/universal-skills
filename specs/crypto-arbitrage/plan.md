# US-CRYPTO-ARBITRAGE — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Parallel crypto arbitrage with pre-trade risk gate. The capability is the text of one workflow skill, `execution_mode: parallel` in `universal_skills/skills/crypto-arbitrage/`. An agent loads it by name. Bound tests in `tests/test_crypto_arbitrage.py` read the skill text. No code path changes with this plan.

## Technical Context

- **Language/Version**: Markdown skill text; Python 3.14 tests (floor 3.12)
- **Primary Dependencies**: `data-fetcher, compute-engine, risk-assessor, report-generator (specialist agents with tools)`
- **Storage**: none in this repository
- **Testing**: pytest, `tests/test_crypto_arbitrage.py`
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library
- **Performance Goals**: N/A
- **Constraints**: one job per skill, portable frontmatter, no private data
- **Scale/Scope**: one skill, 14 rows

## Constitution Check

- R-I, a skill is atomic and portable: pass, one skill folder with its own frontmatter and trigger.
- R-II, paths are legal: pass, the paths below are short kebab-case names.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
universal_skills/skills/crypto-arbitrage/SKILL.md         existing: the skill text
universal_skills/skills/crypto-arbitrage/evals/           existing
universal_skills/skills/crypto-arbitrage/references/      existing
universal_skills/skills/crypto-arbitrage/skill.spec.yml   existing
tests/test_crypto_arbitrage.py                            existing: bound tests
tests/_workflow_skill.py                                  existing: shared skill reader
```

## Phase 0: Research

no unknowns

## Phase 1: Design

The skill declares these steps. Each line names the step heading and its place in the skill.

- `universal_skills/skills/crypto-arbitrage/SKILL.md:86` — `Step 1: Pair Scan`
- `universal_skills/skills/crypto-arbitrage/SKILL.md:93` — `Step 2: Ou Estimate [depends_on: pair-scan]`
- `universal_skills/skills/crypto-arbitrage/SKILL.md:99` — `Step 3: On Chain Check`
- `universal_skills/skills/crypto-arbitrage/SKILL.md:106` — `Step 4: Risk Check [depends_on: ou-estimate, on-chain-check]`
- `universal_skills/skills/crypto-arbitrage/SKILL.md:113` — `Step 5: Execute Arb [depends_on: risk-check]`
- `universal_skills/skills/crypto-arbitrage/SKILL.md:120` — `Step 6: KG Persistence [depends_on: execute-arb]`

Each named failure has one row in the failure recovery table at `universal_skills/skills/crypto-arbitrage/SKILL.md:127`.

### Design answers

- **Owner:** universal-skills owns the skill text; each named tool or specialist keeps its own behaviour.
- **Cohesion:** the steps, their checks and their failure recovery change together in `SKILL.md`.
- **Dependency direction:** the skill names what it calls; nothing it calls depends on this skill.
- **Interface depth:** none: the change adds no abstraction; the skill name is the whole interface.
- **Special cases:** none beyond the failures the skill text names.
- **State:** none stored by the skill; a run keeps its results in the tools it calls.
- **Environment:** endpoints and credentials come from the configuration of the called tools, not from the skill.

## Phase 2: Task approach

One task per row in `tasks.md`. Child rows come before the row that rolls them up.

## Complexity Tracking

none

## Build contract

`python -m pytest -q tests/test_crypto_arbitrage.py` and `uvx pre-commit run --files <changed files>`.

## Production caller chain

The entry point `scion_sdk.connector` (`pyproject.toml:150`) exposes the skills tree. The `universal-installer` skill installs it, and an agent loads `crypto-arbitrage` by name. No path is deleted.

## Cross-repo seams

none: no row of this spec cites a row of another repository.
