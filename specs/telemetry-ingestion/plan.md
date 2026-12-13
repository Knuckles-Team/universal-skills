# US-TELEMETRY-INGESTION — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Give the telemetry-ingestion workflow its full spec family: define the
existing rows (the four steps R001.1 to R001.4, the node kinds R002, the
persistence and recoveries R003) and add the online-eval intake of the
owner direction: implicit feedback ingests as typed nodes linked to their
traces (R004), the intake filter for private fields and duplicate signals
(R005), and the hot-path ingestion journey (R006). The workflow composes
specialist agents over the trace service and the KG tools; the KG holds
the facts.

## Technical Context

- **Language/Version**: Python 3.10+ floor; the workflow is content
  (Markdown, YAML) with pytest checks
- **Primary Dependencies**: none at runtime; the workflow names the trace
  service's tools and the KG write tools (`kg_write`, `graph_write`,
  `graph_query`)
- **Storage**: the KG holds the persisted nodes; the skill folder holds
  the workflow text and its references
- **Testing**: pytest, `tests/test_telemetry_ingestion.py`
- **Target Platform**: any agent harness that loads `SKILL.md` folders and
  the orchestrator that runs the workflow DAG
- **Project Type**: workflow skill (`skill_type: workflow`)
- **Performance Goals**: the ingestion journey runs inside the repository
  pytest budget; the run is bounded by the trace window
- **Constraints**: no third-party product named in a row beyond the tools
  the workflow already names, no credential in the skill, private fields
  never reach the KG
- **Scale/Scope**: one workflow folder, one test module, three specialist
  agents; the KG and the trace service are external

## Constitution Check

- R-I, a skill is atomic and portable: pass, this is a workflow (a pure
  grouping of its specialist agents), portable frontmatter, no private
  data.
- R-II, paths are legal: pass, every new path is short kebab-case under the
  workflow folder, `specs/telemetry-ingestion/` and `tests/`.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
specs/telemetry-ingestion/requirements.md   new: the row table
specs/telemetry-ingestion/test-spec.md      new: the test contract
specs/telemetry-ingestion/tasks.md          new: the task lines
specs/telemetry-ingestion/plan.md           new: this plan
specs/telemetry-ingestion/research.md       new: the research record
specs/telemetry-ingestion/quickstart.md     new: how to run the proof
specs/telemetry-ingestion/contracts/        new: the seam contract
specs/telemetry-ingestion/checklists/       new: the quality checklist
universal_skills/skills/telemetry-ingestion/  existing: the workflow folder
tests/test_telemetry_ingestion.py            existing: the bound tests
```

## Phase 0: Research

No unknowns remain: the three public eval guides are cited in
`research.md`, the KG fact consumer is grounded in the owning repository,
and every assumption below is decided.

## Phase 1: Design

- **Owner.** This repository owns the workflow text and the intake steps;
  the KG holds the facts; the eval family that mines them is the engine's.
- **Cohesion.** One workflow, one purpose: turn production traces into
  eval facts.
- **Dependency direction.** The workflow names its tools; the tools never
  name the workflow.
- **Interface depth.** The node kinds (`ExecutionSummary`,
  `PerformanceAnomaly`, `EvalFeedback`) and the filter contract are the
  interface; the step text stays prose.
- **Special cases.** Duplicate signals collapse; unfilterable signals
  refuse; no traces reports and exits.
- **State.** None in the skill; the KG stores the facts.
- **Environment.** No environment variable and no credential in the skill.

## Phase 2: Task approach

Tasks T001 to T010 in `tasks.md`, one per row: the defined rows bind
their existing tests, the new rows bind planned tests in
`tests/test_telemetry_ingestion.py`. The feedback intake step lands in
the workflow text with the filter lines R005 names.

## Complexity Tracking

No complexity violation: the family adds rows and tests to an existing
workflow and holds no new code path.

## Build contract

`uv run --frozen --no-sync pytest tests/test_telemetry_ingestion.py -q` and
`uvx pre-commit run --all-files` through the validation wave wrapper.

## Production caller chain

The entry point `scion_sdk.connector` exposes the skills tree; an agent
loads `telemetry-ingestion` and the orchestrator runs its specialist
agents in dependency order, each calling the named tools as the verified
caller. The KG holds the persisted nodes.

## Cross-repo seams

- `US-TELEMETRY-INGESTION-R004`: the workflow ingests the eval-feedback facts the engine disagreement and feedback-mining family consumes; see `contracts/eval-feedback-facts.md`.
