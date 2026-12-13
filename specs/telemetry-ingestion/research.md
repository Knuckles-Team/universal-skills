# US-TELEMETRY-INGESTION — Research

## Online-eval intake (R004 to R006)

The owner direction of 2026-12-13 extends this family with the online-eval
intake the workflow was missing: implicit feedback ingests as typed nodes
linked to their traces (R004), the intake filter for private fields and
duplicate signals (R005) and the hot-path ingestion journey (R006). The
three public guides below drove the design (production traces are the
dataset source, checks on intermediate actions, judge validation against
annotated sets, feedback mined from production feeding the eval loop).

Sources:
- https://developers.openai.com/api/docs/guides/evaluation-best-practices
- https://developers.openai.com/api/docs/guides/agent-evals
- https://developers.openai.com/blog/eval-skills

## Grounding

- Entry point: `universal_skills/skills/telemetry-ingestion/SKILL.md:38`
  (the step section) and
  `universal_skills/skills/telemetry-ingestion/skill.spec.yml:5` (the
  compiled steps and their recoveries).
- Existing content: the four steps of `SKILL.md:40` (fetch and filter,
  aggregate, ingest, persist), the error-recovery table of `SKILL.md:65`,
  the specialist agents of `skill.spec.yml:1` (intake, processor,
  validator).
- Existing rows: US-TELEMETRY-INGESTION-R001 (the workflow rollup),
  US-TELEMETRY-INGESTION-R001.1 to US-TELEMETRY-INGESTION-R001.4 (the
  four steps), US-TELEMETRY-INGESTION-R002 (the node kinds),
  US-TELEMETRY-INGESTION-R003 (persistence and recoveries).
- Cross-repo seam (bound by `contracts/eval-feedback-facts.md`): MEDULLA-DECISION-ENGINE-R904.3 consumes the `EvalFeedback` facts this workflow ingests.

## Assumptions

- A-1: The trace service exposes the implicit-feedback signals (acceptance, correction, follow-up retry) alongside traces. Status: decided D-1. Decision: the intake reads the signals with the same trace tools; a source without them ingests traces only and reports the missing signal kind.
- A-2: Duplicate signals for the same trace collapse into one node. Status: decided D-2. Decision: the filter collapses per trace before the write; the node carries the intake digest, so a repeated intake is idempotent.
- A-3: Private fields never reach the KG. Status: decided D-3. Decision: the intake step strips private fields before `kg_write`; an unfilterable signal refuses instead of writing.

## Decisions

- D-1: The feedback intake reads signals through the existing trace tools; no second connection exists.
- D-2: Duplicate signals collapse per trace; the intake digest keeps a repeated run idempotent.
- D-3: Private fields are stripped at intake; an unfilterable signal refuses with its code and stores nothing.

## Gap sweep

- crud: US-TELEMETRY-INGESTION-R004, US-TELEMETRY-INGESTION-R005 (the workflow writes typed nodes; the KG holds the facts)
- consumers: US-TELEMETRY-INGESTION-R004 (the engine disagreement and feedback mining family reads the `EvalFeedback` nodes)
- config: n/a: no knob; the trace window bounds the run (US-TELEMETRY-INGESTION-R001.1)
- docs: US-TELEMETRY-INGESTION-R001 (the seam contract `contracts/eval-feedback-facts.md`; the consumer's contract lives in the owning repository)
- observability: US-TELEMETRY-INGESTION-R003 (the persisted records and the recovery table are the run's reading)
- security-privacy: US-TELEMETRY-INGESTION-R005 (private fields are stripped at intake; an unfilterable signal refuses)
- performance: n/a: the run is bounded by the trace window (US-TELEMETRY-INGESTION-R001.1)
- deploy: n/a: workflow content shipped through the existing entry point (US-TELEMETRY-INGESTION-R001)
- non-goals: n/a: the workflow mines no facts, grades no judge and alerts on drift itself; those are the engine's families (US-TELEMETRY-INGESTION-R001)

## Contradictions

- same-repo: none found for R004 to R006; the feedback intake extends the existing write path instead of a second persistence route.
- cross-repo-index: none found; the mining consumer keeps its own ownership in the engine family.
- constitution: none found; the workflow stays a pure grouping and holds no credential.
- ecosystem-boundaries: none found; the workflow is this repository's, the KG facts and their mining are the engine's.

## Alternatives

- A second workflow dedicated to feedback intake. Rejected: the intake is one step of the same write path; a second workflow would duplicate the fetch and the filter.
- Writing raw signals and filtering at read time. Rejected: private fields must never reach the KG; the filter belongs at intake (R005).

## Review

- Author: the eval-specs lane agent
- Reviewer: the lane reviewer agent, independent of the author, before the branch lands
