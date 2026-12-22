# US-COMPARATIVE-ANALYSIS — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

The skill collects sourced facts and the engine judges them. The live caller is an agent that follows `SKILL.md`. The scripts for pinning, extraction, claim checks and the report exist and are extended.

## Technical Context

- **Language/Version**: Python 3.14 standard, 3.12 floor
- **Primary Dependencies**: Python standard library for the scripts; the served platform operations for ingest and records
- **Storage**: none in the skill; the engine holds the comparison
- **Testing**: pytest (`uv run pytest`) with the tests named in the rows and a stub engine
- **Target Platform**: Linux, macOS and Windows
- **Project Type**: skill library
- **Performance Goals**: a comparison of one with three subjects ends within 60 min, without the ingest time
- **Constraints**: every claim has a source; no class or score is computed in the skill
- **Scale/Scope**: 32 other subjects and 10,000 findings a run

## Constitution Check

- I One owner per concept: pass. The engine owns records and classes. The skill owns the collection steps.
- II Extend before you create: pass. The rows change existing scripts and add none.
- XXIV Complete rows: pass. Every leaf row holds a caller chain, a shape and a test.
- XXI Public files stay portable: pass. No host, person or product is named.
- R-I A skill is atomic and portable: pass. The skill does one job.
- R-II Paths are legal on every platform: pass.

## Project Structure

```text
universal_skills/skills/comparative-analysis/SKILL.md                                existing  the seven steps
universal_skills/skills/comparative-analysis/scripts/pin_source.py                    existing  pins a subject
universal_skills/skills/comparative-analysis/scripts/verify_claims.py                 existing  checks claims again
universal_skills/skills/comparative-analysis/scripts/generate_comparison_report.py    existing  renders the report
tests/test_comparative_analysis.py                                                    existing  row tests
```

## Phase 0: Research

The decisions and the sources are in [research.md](research.md).

## Phase 1: Design

- **Owner.** universal-skills. The skill owns the steps and the wording of the report.
- **Cohesion.** Seven steps lead from the question to the reviewed gaps.
- **Dependency direction.** The skill calls served operations. Nothing in the platform imports the skill.
- **Interface depth.** One request with subjects, levels and an optional earlier comparison.
- **Special cases.** None for a named product.
- **State.** None in the skill. The open comparison is the state of a run, also when many agents write to it.
- **Environment.** The scripts read arguments only.

Steps: (1) subjects and parts, (2) code, (3) specification, features and architecture, (4) performance, (5) claim checks, (6) seal and report, (7) review of gaps. The parts of steps 2, 3 and 4 run at the same time after step 1. Step 5 waits for all of them.

### One skill (US-COMPARATIVE-ANALYSIS-R010)

One skill compares one subject with one or with many. The parallel run is a property of its steps, not a second skill. The table names the new place of everything the second skill holds.

| Part of `comparative-analysis-workflow` | Place in `comparative-analysis` |
|---|---|
| Step 1, gather codebases, papers, registries and diagrams | Step 1. A paper is a subject of the kind `product` with its published version |
| Step 2, classify the inputs and rank them | Step 1. The kind and the levels of each subject are its class; `scripts/discover_projects.py` ranks local projects |
| Step 3, codebase audit | Step 2 (code level) and step 4 (activity facts, checks and complexity) |
| Step 4, architecture discovery with diagrams and hot paths | Step 3, architecture level, capability names `hot-path`; the diagram comes from `scripts/analyze_architecture_diff.py` |
| Step 5, security and test check | Step 3, architecture level, capability names `security` and `testing` |
| Step 6, documentation review and benchmark suites | Step 3, capability names `documentation`; step 4 for benchmark suites |
| Step 7, innovation extraction with its three methods | Step 3, `scripts/extract_innovations.py` with `references/innovation_extraction.md` |
| Step 8, cross reference with the concept registry | Step 3 sends the features; the engine matches them with our rows. `scripts/concept_cross_reference.py` stays for a registry without rows |
| Step 9, architecture gap analysis | Step 6. The gaps of the sealed record |
| Step 10, one report | Step 6. The classes of the record stand in place of scores from 0 to 100 |
| Step 11, record in the graph and removal of temporary files | Step 6 (the record is in the engine) and step 7 (removal) |
| Five agents with their tools | One agent for each part, with the tools of its step |
| Loop guard for each agent | One retry and the call budget of US-COMPARATIVE-ANALYSIS-R008 |
| Failure table, four entries | The failure table of `SKILL.md` |
| Evaluation prompts | `evals/prompts.jsonl` of the one skill |

No other repository names the second skill. Inside this repository the callers are `.bumpversion.cfg`, `docs/skill-catalog-audit.md`, the output path in `SKILL.md`, the specs index and one test module. The implementing change moves all of them.

## Phase 2: Task approach

Order the work by the engine rows it needs. The text of the skill changes last, after the scripts pass. Each task line in tasks.md names one row.

## Complexity Tracking

None. The constitution check passed with no violation.

## Build contract

The change must meet the gate thresholds of the organization constitution.

- Cyclomatic complexity 10 and cognitive complexity 15 per function.
- Words per sentence 20.
- Clone similarity 0.85 blocking at 40 tokens.
- 35 statements, 15 locals, 20 calls and 3 positional arguments per function.

Repository commands: `uv run pytest` for the tests named in the rows and `pre-commit run --all-files`.

## Production caller chain

An agent loads `universal_skills/skills/comparative-analysis/SKILL.md` and follows its steps. Each step calls one script or one served operation.

## Cross-repo seams

- The call budget of a run: `MERISTEM-HARNESS-CYCLE-R023.1` provides, `US-COMPARATIVE-ANALYSIS-R008` consumes. Contract: [contracts/comparison-run.md](contracts/comparison-run.md).
- The comparison record: `MEDULLA-DECISION-ENGINE-R707.7.1` to `R707.7.11` provide, `US-COMPARATIVE-ANALYSIS-R001.1` to `R006` consume. Contract: [contracts/comparison-record.md](contracts/comparison-record.md).
