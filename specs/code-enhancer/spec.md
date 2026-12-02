# US-CODE-ENHANCER — code-enhancer

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/code-enhancer/`
Code: `tests/test_code-enhancer.py`

## User Scanners & Testing

### User Story 1 - code-enhancer (Priority: P1)

Comprehensive code analysis and enhancement skill that performs 31-domain deep- dive reviews of any codebase. Language-agnostic: supports Python, Go, Node, Rust, Java. Use when tasked with "auditing",

## Edge Cases

- Tool unavailable: check tool availability and retry.
- Execution fails: detect error and retry with correct command.

## Requirements

- **FR-001**: The skill executes its primary capability. Rows: `US-CODE-ENHANCER-R001`, `US-CODE-ENHANCER-R001.1` to `.31`.
- **FR-002**: The skill produces valid output with error handling. Rows: `US-CODE-ENHANCER-R002`.
- **FR-003**: The skill handles failures gracefully. Rows: `US-CODE-ENHANCER-R003`.

## Success Criteria

- **SC-001**: The skill performs its primary capability correctly. Rows: `US-CODE-ENHANCER-R001.1` through `.31`.
- **SC-002**: Error handling works as documented. Rows: `US-CODE-ENHANCER-R002`.

## Assumptions

- Required tools and dependencies are accessible.

## Why a new spec

No spec owned the code-enhancer skill.

## Scope and interfaces

In scope: the code-enhancer skill and its 40 execution steps.

Out of scope: the individual tools called by the skill.
