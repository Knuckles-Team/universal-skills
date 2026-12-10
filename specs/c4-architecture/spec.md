# US-C4-ARCHITECTURE — Software architecture documentation and decisions

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/c4-architecture/`
Part: skills.library — Skill library
Depends-on: meristem-kg MCP server (kg_query, kg_pillar_view tools), Mermaid.
Code: `tests/test_c4_architecture.py`

## User Scenarios & Testing

### User Story 1 - Generate C4 architecture documentation from the KG (Priority: P1)

A developer needs to generate software architecture documentation using the C4 model with Mermaid diagrams. The skill queries the Knowledge Graph for real components and containers, generates C4 diagrams at Context/Container/Component/Deployment levels, and writes them to `docs/architecture/`.

**Acceptance Scenarios**:.

1. **Given** a system, **When** the developer invokes c4-architecture, **Then** it queries the KG for components/containers/DEPENDS_ON relationships, creates `docs/architecture/`, writes `c4-context.md` and `c4-containers.md` in Quick Start syntax, adds component/deployment diagrams where they add value, and verifies each diagram has a title, labeled arrows, and under 20 elements.

### User Story 2 - Make architecture decisions from canonical references (Priority: P1)

For forward-looking design questions (split/merge/extract, saga/consistency, ADR drafting), the skill reasons from canonical references (Hohpe, Richards/Ford, Hard Parts, Tar Pit, Kleppmann DDIA, DDD, Team Topologies) rather than intuition.

**Acceptance Scenarios**:.

1. **Given** a design question, **When** the skill runs, **Then** it reframes the question, names trade-off dimensions, walks four lenses (Semantic/DDD, Data/DDIA, Complexity/Tar Pit, Org/Team Topologies), and recommends as the least-worst combination of trade-offs.
2. **Given** the output, **When** the test checks for ADR format, **Then** it finds the required fields: Context, Decision, Consequences.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases with concrete actions.

**Acceptance Scenarios**:.

1. **Given** KG query returns no nodes, **When** the skill detects this, **Then** it falls back to static analysis of the codebase structure.
2. **Given** a diagram has too many elements (over 20), **When** the skill detects this, **Then** it decomposes the diagram into focused sub-diagrams.
3. **Given** an ADR question lacks team count, **When** the skill detects this, **Then** it asks the user before recommending a split.

## Edge Cases

- KG returns no nodes: falls back to static analysis.
- Diagram has too many elements: decompose into focused sub-diagrams.
- ADR question lacks team count: ask the user.

## Requirements

- **FR-001**: The skill generates C4 diagrams from KG data and writes them to docs/architecture/. Rows: `US-C4-ARCHITECTURE-R001`, `US-C4-ARCHITECTURE-R001.1` to `.6`.
- **FR-002**: The skill reasons about architecture decisions from canonical references. Rows: `US-C4-ARCHITECTURE-R002`.
- **FR-003**: The skill has failure recovery cases with concrete actions. Rows: `US-C4-ARCHITECTURE-R003`.

## Success Criteria

- **SC-001**: The skill generates C4 Context and Container diagrams from the KG. Rows: `US-C4-ARCHITECTURE-R001.1`, `US-C4-ARCHITECTURE-R001.3`.
- **SC-002**: Each diagram has a title, labeled arrows, and under 20 elements. Rows: `US-C4-ARCHITECTURE-R001.5`.
- **SC-003**: The skill references canonical architecture references for decision questions. Rows: `US-C4-ARCHITECTURE-R002`.

## Assumptions

- The meristem-kg MCP server is available with kg_query and kg_pillar_view tools.
- Mermaid rendering is supported for diagram output.
- The `docs/architecture/` directory can be created.

## Why a new spec

No spec owns the c4-architecture skill that generates C4 diagrams from the KG and reasons about architecture decisions.

## Scope and interfaces

In scope: the c4-architecture skill, its six steps for diagram generation, the architecture decision workflow, and failure recovery cases.

Out of scope: the meristem-kg MCP server, the Mermaid rendering engine, and the canonical reference documents.
