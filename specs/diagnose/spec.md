# US-DIAGNOSE — Disciplined diagnosis loop for hard bugs and performance regressions

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/diagnose/`
Part: skills.library — Skill library
Depends-on: KG tools (kg_blast_radius, kg_memory_recall), debugger/REPL, test runner.
Code: `tests/test_diagnose.py`

## User Scenarios & Testing

### User Story 1 - Diagnose hard bugs and performance regressions (Priority: P1)

A developer needs to follow a disciplined six-phase diagnosis loop: Build a feedback loop → Reproduce → Minimise → Hypothesise → Instrument → Fix + regression test → Cleanup + post-mortem. The skill ensures every diagnosis follows the method, not intuition.

**Acceptance Scenarios**:.

1. **Given** a bug report, **When** the developer invokes diagnose, **Then** it builds a fast deterministic pass/fail feedback loop (trying 10 construction methods in order), reproduces the exact symptom, gathers KG context, lists 3-5 ranked falsifiable hypotheses, instruments with tagged probes, writes the regression test, applies the fix, cleans up debug instrumentation, and writes a post-mortem.

### User Story 2 - Build the right feedback loop first (Priority: P1)

The skill's core discipline is: spend disproportionate effort on building a fast, deterministic, agent-runnable pass/fail signal. If the right signal is built, the bug is 90% fixed.

**Acceptance Scenarios**:.

1. **Given** a bug, **When** the skill enters Phase 1, **Then** it tries the 10 feedback loop construction methods in order: failing test → curl/HTTP script → CLI invocation → headless browser → replay captured trace → throwaway harness → property/fuzz loop → bisection harness → differential loop → HITL bash script.
2. **Given** a feedback loop is built, **When** the test reads the skill, ** Then** it finds the "Iterate on the loop itself" section asking: can I make it faster, sharper, more deterministic?

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares four failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** no feedback loop can be built, **When** the workflow detects this, ** Then** it stops, lists what was tried, and asks the user for access, a captured artifact, or permission for temporary instrumentation.
2. **Given** the bug fails only intermittently, ** When** the workflow detects this, ** Then** it loops the trigger 100 times or adds stress until the failure rate is debuggable.
3. **Given** the regression test passes before the fix, ** When** the workflow detects this, ** Then** it moves to a seam that reproduces the real call pattern, or records the missing seam as a finding.
4. **Given** debug logs remain after the fix, ** When** the workflow detects this, ** Then** it runs `grep -rn "DEBUG-" .` and deletes each hit.

## Edge Cases

- No feedback loop: stop and ask the user for access or artifacts.
- Intermittent failure: loop the trigger 100x or add stress.
- Test passes before fix: move to a better seam.
- Debug logs remain: grep and delete.

## Requirements

- **FR-001**: The skill follows the six-phase diagnosis flow. Rows: `US-DIAGNOSE-R001`, `US-DIAGNOSE-R001.1` to `.7`.
- **FR-002**: The skill builds a feedback loop before doing anything else. Rows: `US-DIAGNOSE-R002`.
- **FR-003**: The skill generates 3-5 ranked, falsifiable hypotheses. Rows: `US-DIAGNOSE-R003`.
- **FR-004**: The skill has four failure recovery cases. Rows: `US-DIAGNOSE-R004`, `US-DIAGNOSE-R004.1` to `.4`.

## Success Criteria

- **SC-001**: The skill follows all six phases in order. Rows: `US-DIAGNOSE-R001.1` through `.7`.
- **SC-002**: The feedback loop is built before any hypothesis. Rows: `US-DIAGNOSE-R002`.
- **SC-003**: All four failure recovery cases are present. Rows: `US-DIAGNOSE-R004.1` through `.4`.

## Assumptions

- The developer has access to the codebase and KG tools.
- Test runners, debuggers, and CLI tools are available.

## Why a new spec

No spec owns the diagnose skill that follows a disciplined six-phase diagnosis loop for hard bugs and performance regressions.

## Scope and interfaces

In scope: the diagnose skill, its six phases, seven steps, and four failure recovery cases.

Out of scope: the specific bugs being diagnosed, the KG implementation, and the test/debugger tools.
