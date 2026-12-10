# US-REACT-DEVELOPMENT — Type-safe React development with TypeScript (React 18/19)

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/react-development/`
Part: skills.library — Skill library
Depends-on: TypeScript (tsc), React rules/references, npm test/lint.
Code: `tests/test_react_development.py`

## User Scanners & Testing

### User Story 1 - Build type-safe React applications following rules (Priority: P1)

A developer needs type-safe React development with TypeScript covering components, hooks, events, Server Components, routing, performance optimization, and architectural best practices for React 18/19.

**Acceptance Scanners**.

1. **Given** a React development task, **When** the developer loads react-development, ** Then** it locates the relevant guidance (ls references/rules, topic file exists), reads the matching rule or reference file (sed -n 1,60p rules/..., states incorrect and correct patterns), implements the change in typed TypeScript (npx tsc --noEmit, no type errors), runs tests and linter (npm test, npm run lint, both exit 0), and checks CRITICAL rules (grep -n "CRITICAL" SKILL.md, no violations).

## Edge Cases

- tsc reports implicit any: apply typings from event-handlers.md.
- Hydration mismatch: apply rendering-hydration-no-flicker.md.
- forwardRef errors on React 19: pass ref as a prop.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-REACT-DEVELOPMENT-R001`, `US-REACT-DEVELOPMENT-R001.1` to `.5`.
- **FR-002**: The workflow enforces tsc --noEmit with zero type errors. Rows: `US-REACT-DEVELOPMENT-R002`.
- **FR-003**: The workflow enforces npm test and npm run lint exit 0. Rows: `US-REACT-DEVELOPMENT-R003`.

## Success Criteria

- **SC-001**: The workflow locates, reads, implements, tests, and checks CRITICAL rules. Rows: `US-REACT-DEVELOPMENT-R001.1` through `.5`.
- **SC-002**: tsc --noEmit has zero type errors. Rows: `US-REACT-DEVELOPMENT-R002`.

## Assumptions

- TypeScript and React are installed in the project.
- Rules and references files are in the skill directory.

## Why a new spec

No spec owns the react-development skill that provides type-safe React development guidance.

## Scope and interfaces

In scope: the react-development skill and its five steps.

Out of scope: the individual React components, the TypeScript compiler, and the rules files.
