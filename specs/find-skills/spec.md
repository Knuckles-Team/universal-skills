# US-FIND-SKILLS — Discover and rank skills for a task

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/find-skills/`
Part: skills.library — Skill library
Depends-on: skills.find, skills.peers.recommend (MCP operations).
Code: `tests/test_find_skills.py`

## User Scenarios & Testing

### User Story 1 - Find and rank skills for a task (Priority: P1)

A user needs to find the skills that fit a task and rank them by quality score and by peer use. The skill lists skills and install commands, never installs a skill.

**Acceptance Scenarios**:.

1. **Given** a task description, **When** the find-skills skill runs, ** Then** it describes the task in one sentence, searches for skills with skills.find, reads quality score and eval count, asks for peer recommendations via skills.peers.recommend, and reports at most five skills with name, tier, quality score, and install command.

### User Story 2 - Enforce discovery rules (Priority: P1)

The skill never installs a skill. It never calls skills.tier.promote. It handles PEER_COHORT_TOO_SMALL and POLICY_DENIED correctly.

**Acceptance Scenarios**:.

1. **Given** the skill text, ** When** the test checks for forbidden actions, **Then** it finds no calls to skills.tier.promote and no install commands.
2. **Given** a PEER_COHORT_TOO_SMALL response, ** When** the workflow handles this, ** Then** it reports that no peer list exists and ranks by quality score only.
3. **Given** a POLICY_DENIED response, ** When** the workflow handles this, ** Then** it stops and reports the missing grant.

### User Story 3 - Recover from common failures (Priority: P2)

The skill declares five failure recovery cases.

**Acceptance Scenarios**:.

1. **Given** Step 1 fails (sentence not one task), ** When** the workflow detects this, ** Then** it splits the task and runs the skill once for each part.
2. **Given** Step 2 fails (no skills listed), ** When** the workflow detects this, ** Then** it uses a shorter sentence and searches again.
3. **Given** Step 3 fails (missing eval count), ** When** the workflow detects this, ** Then** it marks a result with no eval runs as unproven and ranks it last.
4. **Given** Step 4 fails (PEER_COHORT_TOO_SMALL), ** When** the workflow detects this, ** Then** it reports that no peer list exists.
5. **Given** Step 5 fails (incomplete table), ** When** the workflow detects this, ** Then** it cuts the list to five best and adds the missing field.

## Edge Cases

- Sentence names multiple tasks: split the task.
- No skills found: use shorter sentence.
- Missing eval count: mark as unproven, rank last.
- PEER_COHORT_TOO_SMALL: report no peer list, rank by quality only.
- Table incomplete: cut to five, add missing fields.

## Requirements

- **FR-001**: The skill executes the five-step discovery flow. Rows: `US-FIND-SKILLS-R001`, `US-FIND-SKILLS-R001.1` to `.5`.
- **FR-002**: The skill enforces forbidden actions (no promote, no install). Rows: `US-FIND-SKILLS-R002`.
- **FR-003**: The skill has five failure recovery cases. Rows: `US-FIND-SKILLS-R003`, `US-FIND-SKILLS-R003.1` to `.5`.

## Success Criteria

- **SC-001**: The skill reports at most five skills with all four fields. Rows: `US-FIND-SKILLS-R001.5`.
- **SC-002**: The skill never calls skills.tier.promote. Rows: `US-FIND-SKILLS-R002`.
- **SC-003**: All five failure recovery cases are present. Rows: `US-FIND-SKILLS-R003.1` through `.5`.

## Assumptions

- The skills.find and skills.peers.recommend MCP operations are available.
- The peer cohort has enough peers for meaningful recommendations.

## Why a new spec

No spec owns the find-skills capability that discovers and ranks skills for a task.

## Scope and interfaces

In scope: the find-skills skill, its five steps, and five failure recovery cases.

Out of scope: the skills discovery engine, the peer recommendation system, and the individual skills.
