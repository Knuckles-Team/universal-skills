# US-PERSONAL-FITNESS-TRAINER — Assess fitness goals and register workout routines with wger

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `HEALTH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/personal-fitness-trainer/`
Part: skills.library — Skill library
Depends-on: data-collector, analyzer-agent (specialist agents with tools).
Code: `tests/test_personal_fitness_trainer.py`

## User Scanners & Testing

### User Story 1 - Assess goals, query exercises, construct routine, register with wger (Priority: P1)

A health-wellness-coordinator needs to assess user fitness goals, query appropriate strength training exercises, construct a custom workout routine, and register it using wger-agent tools.

**Acceptance Scanners**.

1. **Given** fitness goals and muscle groups, ** When** the coordinator loads personal-fitness-trainer, ** Then** it assesses goals and queries exercises (data-collector with wger_exercise, exercises match the muscle group), creates the routine (analyzer-agent with wger_routine and wger_routineconfig, routine lists its days and exercises), and persists with graph_write (graph_query returns the new nodes).

## Edge Cases

- Exercise query fails: retry with different muscle group.
- Routine creation fails: retry with different exercise selection.
- graph_write fails: retry with simpler node type.

## Requirements

- **FR-001**: The workflow invokes three steps across two specialist agents in sequential mode. Rows: `US-PERSONAL-FITNESS-TRAINER-R001`, `US-PERSONAL-FITNESS-TRAINER-R001.1` to `.3`.
- **FR-002**: The workflow enforces exercise matching the muscle group. Rows: `US-PERSONAL-FITNESS-TRAINER-R002`.
- **FR-003**: The workflow persists results to the KG. Rows: `US-PERSONAL-FITNESS-TRAINER-R003`.

## Success Criteria

- **SC-001**: The workflow assesses, queries, creates routine, and persists. Rows: `US-PERSONAL-FITNESS-TRAINER-R001.1` through `.3`.
- **SC-002**: Exercises match the muscle group. Rows: `US-PERSONAL-FITNESS-TRAINER-R002`.

## Assumptions

- The health-wellness-coordinator agent is available.
- wger-agent tools (wger_exercise, wger_routine, wger_routineconfig) are accessible.

## Why a new spec

No spec owns the personal-fitness-trainer skill that assesses fitness goals and registers workout routines.

## Scope and interfaces

In scope: the personal-fitness-trainer skill and its three steps across two specialist agents.

Out of scope: the individual fitness goals, the wger-agent tools, and the Knowledge Graph.
