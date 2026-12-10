# US-ZOOM-OUT — Give broader context and higher-level code perspective

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/zoom-out/`
Part: skills.library — Skill library
Depends-on: grep, ls (shell commands).
Code: `tests/test_zoom_out.py`

## User Scanners & Testing

### User Story 1 - Zoom out and map relevant modules with domain glossary vocabulary (Priority: P1)

An agent needs to zoom out and give broader context or a higher-level perspective: identify the area in question, list surrounding modules, find callers one layer up, and write a map using the project's domain glossary vocabulary.

**Acceptance Scenarios**.

1. **Given** an area of code to understand, **When** the agent loads zoom-out, ** Then** it identifies the area (grep -rn for symbol/file name, lists definitions and call sites), lists surrounding modules (ls directory of the area, neighboring modules named in the map), finds callers one layer up (grep -rn "import <module>" ., each caller appears in output), and writes the map using domain glossary vocabulary (checks terms with grep against CONTEXT.md docs/, flags terms not in glossary).

## Edge Cases

- No call sites: search re-exporting module and string references.
- No glossary exists: state so and use code names.
- Map too detailed: go up one more layer.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-ZOOM-OUT-R001`, `US-ZOOM-OUT-R001.1` to `.4`.
- **FR-002**: The workflow checks terms against the domain glossary. Rows: `US-ZOOM-OUT-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-ZOOM-OUT-R003`.

## Success Criteria

- **SC-001**: The workflow identifies, lists, finds callers, and writes map. Rows: `US-ZOOM-OUT-R001.1` through `.4`.
- **SC-002**: Terms are validated against the glossary. Rows: `US-ZOOM-OUT-R002`.

## Assumptions

- The project has a CONTEXT.md or glossary file in docs/.

## Why a new spec

No spec owns the zoom-out skill that provides broader context and higher-level code perspective.

## Scope and interfaces

In scope: the zoom-out skill and its four steps.

Out of scope: the individual code modules, the grep/ls commands, and the glossary vocabulary.
