# US-MERMAID-DIAGRAMS — Create software diagrams using Mermaid syntax

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DOCS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/mermaid-diagrams/`
Part: skills.library — Skill library
Depends-on: Mermaid syntax, diagram rendering.
Code: `tests/test_mermaid_diagrams.py`

## User Scanners & Testing

### User Story 1 - Create class, sequence, flowchart, ERD, C4, state, git, gantt, and pie charts (Priority: P1)

A developer needs to create, visualize, or document software through diagrams: class diagrams, sequence diagrams, flowcharts, ERD, C4 architecture, state diagrams, git graphs, gantt charts, and pie charts using Mermaid syntax.

**Acceptance Scanners**.

1. **Given** a diagram type and topic, ** When** the developer loads mermaid-diagrams, ** Then** it selects the right diagram type (Class: domain modeling, OOP, entity relationships; Sequence: API flows, auth, component interactions; Flowchart: processes, algorithms, user journeys, business logic; ERD: database schemas, data modeling; C4: architecture; State: state machines; Git: branching workflows; Gantt: project timelines; Pie: data distribution), writes the Mermaid syntax, and renders the diagram.

## Edge Cases

- Diagram syntax error: fix Mermaid syntax and retry.
- Diagram type not supported: use a supported type.
- Rendering fails: check syntax and retry.

## Requirements

- **FR-001**: The workflow supports nine diagram types. Rows: `US-MERMAID-DIAGRAMS-R001`, `US-MERMAID-DIAGRAMS-R001.1` to `.9`.
- **FR-002**: The workflow enforces Mermaid syntax compliance. Rows: `US-MERMAID-DIAGRAMS-R002`.
- **FR-003**: The workflow does not create general images or UI mockups (use generate_image instead). Rows: `US-MERMAID-DIAGRAMS-R003`.

## Success Criteria

- **SC-001**: The workflow supports all nine diagram types. Rows: `US-MERMAID-DIAGRAMS-R001.1` through `.9`.
- **SC-002**: Mermaid syntax compliance is enforced. Rows: `US-MERMAID-DIAGRAMS-R002`.

## Assumptions

- Mermaid syntax is valid.

## Why a new spec

No spec owns the mermaid-diagrams skill that creates software diagrams using Mermaid syntax.

## Scope and interfaces

In scope: the mermaid-diagrams skill and its nine diagram types.

Out of scope: the individual diagrams, the Mermaid syntax, and the rendering engine.
