# US-SKILL-EVAL-AUTHOR — Author an eval suite for a skill

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/skill-eval-author/`
Depends-on: skills.eval.case.add, skills.eval.calibrate (MCP operations).
Code: `tests/test_skill_eval_author.py`

## User Scenarios & Testing

### User Story 1 - Build an eval suite for a skill (Priority: P1)

A developer needs to build an eval suite with the right case mix: golden cases with tool mocks, real prompts from traces, author-judged cases, a calibrated judge, and an ablation check. The engine runs and scores the suite.

**Acceptance Scenarios**:.

1. **Given** a skill with no evals or a changed skill, ** When** the eval-author skill runs, ** Then** it adds one golden case with tool mocks, adds real prompts from traces, adds author-judged cases last, calibrates the judge against an annotated set, and runs the suite reading the band.

### User Story 2 - Enforce case ordering (Priority: P1)

The skill must add golden cases first, real trace cases second, and author-judged cases last. This ordering must be verifiable.

**Acceptance Scenarios**:.

1. **Given** the eval suite, ** When** the test checks case order, ** Then** it finds golden cases first, trace cases second, author-judged last.
2. **Given** the judge calibration, ** When** the test checks, ** Then** it finds the agreement score above the engine minimum.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** judge calibration fails (agreement below minimum), ** When** the evaluator detects this, ** Then** it adds more annotated cases and recalibrates.
2. **Given** a case is rejected by the engine, ** When** the evaluator detects this, ** Then** it fixes the case format and re-adds.
3. **Given** ablation results are inconclusive, ** When** the evaluator detects this, ** Then** it adds more ablation cases.

## Edge Cases

- Judge calibration fails: add more cases and recalibrate.
- Case rejected: fix format and re-add.
- Inconclusive ablation: add more cases.

## Requirements

- **FR-001**: The skill builds an eval suite with the correct case mix. Rows: `US-SKILL-EVAL-AUTHOR-R001`, `US-SKILL-EVAL-AUTHOR-R001.1` to `.4`.
- **FR-002**: The skill enforces case ordering (golden → trace → author-judged). Rows: `US-SKILL-EVAL-AUTHOR-R002`.
- **FR-003**: The skill enforces judge calibration above the minimum. Rows: `US-SKILL-EVAL-AUTHOR-R003`.
- **FR-004**: The skill has failure recovery cases. Rows: `US-SKILL-EVAL-AUTHOR-R004`.
- **FR-005**: The skill authors adversarial and fault cases into the suite. Rows: `US-SKILL-EVAL-AUTHOR-R005`.
- **FR-006**: The skill's cases grade steps, not only the final answer. Rows: `US-SKILL-EVAL-AUTHOR-R006`.
- **FR-007**: The authoring journey proves the hot path. Rows: `US-SKILL-EVAL-AUTHOR-R007`.

## Success Criteria

- **SC-001**: The suite has all three case types in correct order. Rows: `US-SKILL-EVAL-AUTHOR-R001.1` through `.4`.
- **SC-002**: The judge calibration agreement score is above the minimum. Rows: `US-SKILL-EVAL-AUTHOR-R003`.
- **SC-003**: The suite holds adversarial and fault cases with their markers, and every trace case carries its trajectory and forbidden lists. Rows: `US-SKILL-EVAL-AUTHOR-R005`, `US-SKILL-EVAL-AUTHOR-R006`.

## Assumptions

- The skills.eval.case.add and skills.eval.calibrate MCP operations are available.
- The engine minimum judge agreement score is known.

## Why a new spec

No spec owns the skill-eval-author capability that builds eval suites for skills.

## Scope and interfaces

In scope: the skill-eval-author skill, its four steps, and case ordering enforcement.

Out of scope: the skills.eval MCP operations, the engine scorer, and the individual skill being evaluated.
