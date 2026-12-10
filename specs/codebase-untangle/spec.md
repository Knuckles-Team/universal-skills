# US-CODEBASE-UNTANGLE — Redesign a tangled repository

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `MEDULLA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/codebase-untangle/`
Part: skills.library — Skill library
Depends-on: kiss-census, complexity-census (cccc), dupehound, jscpd-census, coupling gate, state-machine-census.
Code: `tests/test_codebase_untangle.py`

## User Scenarios & Testing

### User Story 1 - Redesign a tangled repository (Priority: P1)

A maintainer needs to redesign a tangled repository so that a change lands in one place. The skill lists every structural problem before changing anything, redesigns from first principles with a decision log, files the redesign as spec rows, then fixes and reviews until nothing worth fixing remains.

**Acceptance Scenarios**:.

1. **Given** a tangled repository, **When** the maintainer loads codebase-untangle, **Then** it settles comments and tests, writes a problem list (hidden links, needless links, surplus, special cases, custom code in environment, implicit lifecycles), runs gates read-only, redesigns from first principles, files spec rows before code, fixes at root, and reviews until clean.
2. **Given** the workflow output, **When** the test reads the "Done means" section, **Then** it finds: few special cases, a typical change touches one place, imports point toward stable code, every gate is green.

### User Story 2 - File spec rows before writing any code (Priority: P1)

The skill follows the spec-kit flow: route each part to its owning repository, extend the owning spec first, add rows with a bound test and a `Shape:` sentence, then plan and tasks. Never write code for a part that has no row.

**Acceptance Scenarios**:.

1. **Given** a problem list item, **When** the skill reaches step 5, **Then** it extends the owning spec first, adds rows with a bound test, then plans and tasks. No code is written until rows exist.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares three failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** a gate stays red after the fix, **When** the workflow detects this, **Then** it reverts the patch, returns to the problem list, and redesigns the unit.
2. **Given** a decision has no matching problem (speculative abstraction), **When** the workflow detects this, **Then** it deletes the decision and the abstraction.
3. **Given** a reviewer finds new problems each pass, **When** the workflow detects this, **Then** it repeats the Procedure from step 2 on remaining items.

## Edge Cases

- A gate stays red: revert the patch, return to problem list, redesign.
- Speculative abstraction (decision has no problem): delete it.
- Reviewer finds new problems: repeat from step 2.

## Requirements

- **FR-001**: The skill follows the seven-step Procedure. Rows: `US-CODEBASE-UNTANGLE-R001`, `US-CODEBASE-UNTANGLE-R001.1` to `.7`.
- **FR-002**: The skill files spec rows before writing any code. Rows: `US-CODEBASE-UNTANGLE-R002`.
- **FR-003**: The skill has three failure recovery cases. Rows: `US-CODEBASE-UNTANGLE-R003`, `US-CODEBASE-UNTANGLE-R003.1` to `.3`.

## Success Criteria

- **SC-001**: The skill completes the seven-step Procedure. Rows: `US-CODEBASE-UNTANGLE-R001.1` through `.7`.
- **SC-002**: No code is written for a part that has no spec row. Rows: `US-CODEBASE-UNTANGLE-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-CODEBASE-UNTANGLE-R003.1` through `.3`.

## Assumptions

- The repository has git history and gates installed.
- The speckit flow tools (specify, plan, tasks) are available.
- Gate tools (kiss-census, complexity-census, dupehound, jscpd-census, coupling, state-machine-census) are available.

## Why a new spec

No spec owns the codebase-untangle skill that redesigns a tangled repository from first principles.

## Scope and interfaces

In scope: the codebase-untangle skill, its seven-step Procedure, and three failure recovery cases.

Out of scope: the individual gate tools, the speckit flow tools, and the specific codebase being refactored.
