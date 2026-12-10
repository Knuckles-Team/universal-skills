# US-CODE-WALKTHROUGH — Generate linear codebase walkthroughs

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/code-walkthrough/`
Part: skills.library — Skill library
Depends-on: pure-prompt capability (no bundled script).
Code: `tests/test_code_walkthrough.py`

## User Scenarios & Testing

### User Story 1 - Generate linear markdown walkthroughs of a codebase (Priority: P1)

A developer needs a linear, step-by-step walkthrough of a codebase or implementation. The skill identifies core components, explains data flow, links to specific files and line ranges, and uses a clear linear narrative.

**Acceptance Scenarios**:.

1. **Given** a target path, **When** the skill runs, **Then** it locates entry points with `ls -R` and `grep "def main"`, identifies core components with `grep "^class \|^def "`, traces data flow with `grep <function name>`, writes a linear markdown walkthrough to `walkthrough.md`, and verifies each cited line range exists.

### User Story 2 - Verify each citation is accurate (Priority: P1)

Every file and line reference in the walkthrough must be verified against the actual code.

**Acceptance Scenarios**:.

1. **Given** the generated walkthrough.md, **When** the test reads it, **Then** it verifies every `.py:`, `:L[0-9]` citation exists via `sed -n '<a>,<b>p' <file>`.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares three failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** cited lines no longer match (code changed), **When** the skill detects this, **Then** it reopens the file with `sed -n` for the range, corrects the reference, and re-checks.
2. **Given** a component is skipped (entry points not fully enumerated), **When** the skill detects this, **Then** it reruns the grep, adds the missing component, and re-traces data flow.
3. **Given** the path is too large to cover, **When** the skill detects this, **Then** it asks the user to narrow to one package or feature.

## Edge Cases

- Cited lines no longer match: re-open with `sed -n`, correct the reference.
- A component is skipped: rerun grep, add the missing component.
- Path too large: ask the user to narrow scope.

## Requirements

- **FR-001**: The skill locates entry points, identifies core components, traces data flow, and writes walkthrough.md. Rows: `US-CODE-WALKTHROUGH-R001`, `US-CODE-WALKTHROUGH-R001.1` to `.4`.
- **FR-002**: The skill verifies every cited line range exists. Rows: `US-CODE-WALKTHROUGH-R002`.
- **FR-003**: The skill has three failure recovery cases. Rows: `US-CODE-WALKTHROUGH-R003`, `US-CODE-WALKTHROUGH-R003.1` to `.3`.

## Success Criteria

- **SC-001**: The skill generates a walkthrough.md with file and line references. Rows: `US-CODE-WALKTHROUGH-R001.1` through `.4`.
- **SC-002**: Every citation in walkthrough.md is verified. Rows: `US-CODE-WALKTHROUGH-R002`.

## Assumptions

- The target path is accessible on the filesystem.
- grep, ls, sed, and other Unix tools are available.

## Why a new spec

No spec owns the code-walkthrough capability that generates linear markdown walkthroughs of a codebase.

## Scope and interfaces

In scope: the code-walkthrough skill, its four steps, and three failure recovery cases.

Out of scope: the codebase being walked through, and the specific files and functions within it.
