# US-SDD-IMPLEMENTER — Implement verified Spec Kit tasks

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/sdd-implementer/`
Depends-on: SDDManager, Task Pydantic models, spec.md, plan.md, tasks.md, KG tools.
Code: `tests/test_sdd_implementer.py`

## User Scenarios & Testing

### User Story 1 - Implement verified tasks from tasks.md (Priority: P1)

A Senior Software Engineer needs to execute one task or a safe set of independent tasks from tracked specs/<stable-id>/tasks.md, run tests, and record evidence-backed completion in that file.

**Acceptance Scenarios**:.

1. **Given** a pending task in tasks.md, ** When** the implementer loads, ** Then** it lists pending work, reads the constitution, searches for analogues, implements through existing entry points, runs mapped tests, and marks the task `[X]` with evidence only after passing.
2. **Given** the workflow output, ** When** the test reads tasks.md, ** Then** it finds the task marked `[X]` with evidence and commit reference, and the docs updated.

### User Story 2 - Enforce dependency and file-path constraints (Priority: P1)

The implementer must honor task dependencies (no task runs unless all `[X]`), file-path constraints (no two concurrent tasks edit the same files), and CONCEPT tagging on every changed module.

**Acceptance Scenarios**:.

1. **Given** a task with dependencies, ** When** the implementer runs, ** Then** it verifies all dependencies are `[X]`.
2. **Given** the implemented code, ** When** the test checks, ** Then** every changed module has a `CONCEPT:[ID]` tag from kg_concept_search.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares two failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** mapped tests fail, ** When** the implementer detects this, ** Then** it leaves the task unchecked, records failing output in tasks.md, fixes the code, and marks `[X]` only after passing.
2. **Given** kg_analogy_search returns a similar concept (0.7+), ** When** the implementer detects this, ** Then** it extends the existing implementation instead of adding parallel code.

## Edge Cases

- Tests fail: leave unchecked, record output, fix and re-run.
- Similar concept exists (0.7+): extend existing, don't duplicate.

## Requirements

- **FR-001**: The skill follows the five-step implementation flow. Rows: `US-SDD-IMPLEMENTER-R001`, `US-SDD-IMPLEMENTER-R001.1` to `.5`.
- **FR-002**: The skill enforces dependency, file-path, and CONCEPT tagging constraints. Rows: `US-SDD-IMPLEMENTER-R002`.
- **FR-003**: The skill has two failure recovery cases. Rows: `US-SDD-IMPLEMENTER-R003`, `US-SDD-IMPLEMENTER-R003.1` to `.2`.

## Success Criteria

- **SC-001**: The skill follows all five steps. Rows: `US-SDD-IMPLEMENTER-R001.1` through `.5`.
- **SC-002**: Every changed module has a CONCEPT tag. Rows: `US-SDD-IMPLEMENTER-R002`.

## Assumptions

- The SDDManager and Task models are available.
- KG tools (get_constitution, analogy_search, concept_search) are available.

## Why a new spec

No spec owns the sdd-implementer capability that implements verified Spec Kit tasks with evidence-backed completion.

## Scope and interfaces

In scope: the sdd-implementer skill, its five steps, and two failure recovery cases.

Out of scope: the SDDManager, the KG tools, the individual tasks, and the specific implementations.
