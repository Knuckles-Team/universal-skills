# US-GATES-AND-CODE-PLACEMENT — Quality gate enforcement and code placement rules

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/gates-and-code-placement/`
Part: skills.library — Skill library
Depends-on: kiss-census, complexity-census (cccc), jscpd-census, dupehound, tracked-privacy, secret-history, coupling gate, state-machine-census, sql-interpolation, select-star.
Code: `tests/test_gates_and_code_placement.py`

## User Scenarios & Testing

### User Story 1 - Explain what each quality gate enforces (Priority: P1)

A developer needs to understand what each shared pipelines quality gate actually enforces (complexity, KISS, clone, privacy, secret-history) and the one-sentence rule for which repository new code belongs in. The skill serves as the hook source for gate failures and pre-code-placement guidance.

**Acceptance Scenarios**:.

1. **Given** a gate failure, ** When** the developer consults gates-and-code-placement, ** Then** it explains the gate's purpose, what it measures, and the concrete recovery action.
2. **Given** a new code question, ** When** the developer consults the skill, ** Then** it explains the dependency direction pipelines → medulla → scion-sdk → meristem → agent-webui → arbora and the rule: new code goes to the repository that owns that capability.

### User Story 2 - Enforce code placement by ownership (Priority: P1)

The skill enforces that new code goes to the owning repository, never to whichever checkout is open. The dependency direction runs pipelines → medulla → scion-sdk → meristem → agent-webui → arbora.

**Acceptance Scenarios**:.

1. **Given** a piece of new code, ** When** the developer consults the code placement section, ** Then** durable graph storage/query/reasoning → medulla, connector transport/manifests/certification → scion-sdk, agent orchestration → meristem, MCP/REST/control-plane → arbora, shared CI/quality → pipelines.
2. **Given** the skill text, ** When** the test reads the code placement section, ** Then** it finds the explicit rule and the five-repository ownership mapping.

### User Story 3 - Enforce clone and privacy gates (Priority: P1)

Two independent clone gates: jscpd-differential (baseline comparison, no suppression) and dupehound-changed (structural reimplementations, hand-written register that rots). Two privacy/secret gates: tracked-privacy (absolute zero tolerance, fails closed) and secret-history (no allowlist, one reviewed inline marker).

**Acceptance Scenarios**:.

1. **Given** a clone finding, ** When** the test reads the skill, ** Then** it finds both jscpd-differential and dupehound-changed are described with their identity mechanisms and the fact that they have no suppression/baseline files.
2. **Given** a privacy/secret question, ** When** the test reads the skill, ** Then** it finds tracked-privacy requires zero findings, fails closed (exit 2), and secret-history has no allowlist, only one reviewed inline marker.

### User Story 4 - Recover from common failures (Priority: P2)

The skill declares failure recovery cases with concrete actions.

**Acceptance Scenarios**:.

1. **Given** a gate fails, ** When** the developer consults the recovery section, ** Then** they find the gate-specific recovery action.
2. **Given** a code placement question, ** When** the developer consults the skill, ** Then** they read the owning repository's AGENTS.md for the authoritative answer.

## Edge Cases

- Gate identity mechanism differs (jscpd vs dupehound): the skill explains both.
- Privacy gate fails: the skill states zero tolerance, no allowlist.
- Code placement unclear: read the owning repository's AGENTS.md.

## Requirements

- **FR-001**: The skill explains all six quality gates (complexity, KISS, clones x2, privacy, secret-history). Rows: `US-GATES-AND-CODE-PLACEMENT-R001`, `US-GATES-AND-CODE-PLACEMENT-R001.1` to `.6`.
- **FR-002**: The skill enforces code placement by repository ownership. Rows: `US-GATES-AND-CODE-PLACEMENT-R002`.
- **FR-003**: The skill enforces clone gate identity mechanisms (no suppression, no baseline). Rows: `US-GATES-AND-CODE-PLACEMENT-R003`.
- **FR-004**: The skill enforces privacy/secret history zero tolerance. Rows: `US-GATES-AND-CODE-PLACEMENT-R004`.
- **FR-005**: The skill documents the two query-security gates as the gate source implements them: `sql-interpolation` refuses SQL statement text built by interpolation and `select-star` refuses a production `SELECT` that projects every column with a star, each with its finding code, its fix path and its per-repo policy table. Rows: `US-GATES-AND-CODE-PLACEMENT-R005`.

## Success Criteria

- **SC-001**: The skill explains all six quality gates. Rows: `US-GATES-AND-CODE-PLACEMENT-R001.1` through `.6`.
- **SC-002**: The skill enforces the pipelines → medulla → scion-sdk → meristem → agent-webui → arbora dependency direction. Rows: `US-GATES-AND-CODE-PLACEMENT-R002`.
- **SC-003**: The skill documents clone gate identity mechanisms (no suppression, no baseline). Rows: `US-GATES-AND-CODE-PLACEMENT-R003`.
- **SC-004**: The skill documents both query-security gates with their finding codes (`SQL_INTERPOLATION`, `SELECT_STAR`) and both policy tables. Rows: `US-GATES-AND-CODE-PLACEMENT-R005`.

## Assumptions

- The pipeline quality gates are installed in the repository.
- The five-repository dependency structure (pipelines → medulla → scion-sdk → meristem → agent-webui → arbora) is maintained.

## Why a new spec

No spec owns the gates-and-code-placement skill that explains quality gate enforcement and code placement rules.

## Scope and interfaces

In scope: the gates-and-code-placement skill, its explanation of all six gates, code placement rules, and clone/privacy enforcement details.

Out of scope: the individual gate implementations, the five repository ownership decisions (which are in AGENTS.md), and the clone detection binaries.
