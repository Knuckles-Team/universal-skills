# US-AGENTS-MD-GENERATOR — Generate AGENTS.md for AI coding agent optimization

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/agents-md-generator/`
Part: skills.library — Skill library
Depends-on: generate_agents_md.py script, pyproject.toml, project tree viewer.
Code: `tests/test_agents_md_generator.py`

## User Scenarios & Testing

### User Story 1 - Generate AGENTS.md for AI coding agents (Priority: P1)

A developer needs to generate a robust AGENTS.md file (the "README for AI coding agents") for a project: auto-extract metadata from pyproject.toml, generate a dynamic file tree, include Mermaid architecture and workflow diagrams, and apply battle-tested structure optimized for high agent performance.

**Acceptance Scenarios**.

1. **Given** a project path, **When** the developer loads agents-md-generator, ** Then** it parses pyproject.toml (project name, description, scripts), generates a text-based tree view (ignoring .git, __pycache__, etc.), creates standardized Mermaid diagrams (Architecture and Workflow), and applies the "Always/Ask first/Never" boundary structure.

## Edge Cases

- pyproject.toml missing: ask user for project metadata.
- Project tree generation fails: list directory manually.
- Mermaid rendering fails: output text diagram fallback.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-AGENTS-MD-GENERATOR-R001`, `US-AGENTS-MD-GENERATOR-R001.1` to `.11`.
- **FR-002**: The workflow enforces pyproject.toml metadata extraction. Rows: `US-AGENTS-MD-GENERATOR-R002`.
- **FR-003**: The workflow includes Mermaid diagrams. Rows: `US-AGENTS-MD-GENERATOR-R003`.

## Success Criteria

- **SC-001**: The workflow extracts metadata, generates tree, creates diagrams, and outputs AGENTS.md. Rows: `US-AGENTS-MD-GENERATOR-R001.1` through `.11`.
- **SC-002**: pyproject.toml metadata is extracted automatically. Rows: `US-AGENTS-MD-GENERATOR-R002`.

## Assumptions

- The project has a pyproject.toml at its root.
- generate_agents_md.py script is available.

## Why a new spec

No spec owns the agents-md-generator skill that generates AGENTS.md for AI coding agents.

## Scope and interfaces

In scope: the agents-md-generator skill and its eleven steps.

Out of scope: the individual project, the pyproject.toml file, and the Mermaid diagrams.
