# US-COMPARATIVE-ANALYSIS — Compare one project with one or many others

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MEDULLA-DECISION-ENGINE-R707.7`, `MERISTEM-HARNESS-CYCLE-R023.1`, `MERISTEM-HARNESS-CYCLE-R023.2`, `ARBORA-OPS-R022.2.14`.

## Delivery mapping

Component: `universal_skills/skills/comparative-analysis/`
Depends-on: the engine comparison record, the served ingest operation.
Code: `tests/test_comparative_analysis.py`

## User Scenarios & Testing

### User Story 1 - Compare our project with others and trust the answer (Priority: P1)

A person asks how one of our projects compares with one or more others. The skill collects sourced facts at each level that applies. The engine ranks them and keeps the record. The person decides which gaps become proposals.

**Acceptance Scenarios**:

1. **Given** one project of ours and three others, **When** the person asks for a comparison, **Then** the report shows one matrix that says where we lead, lag and stand alone, with a source for each cell.
2. **Given** a product without published source, **When** the code level is requested, **Then** the report says that the level is not available.
3. **Given** a sealed comparison with gaps, **When** the person proposes one, **Then** one spec proposal is filed and it names no other product.
4. **Given** an earlier comparison, **When** one of the others has a new release, **Then** the new report opens with what changed.

### User Story 2 - Compare with many others in one go (Priority: P1)

A person compares one project with many others. Several agents collect the facts at the same time and write to one record. The person gets one report and decides the gaps.

**Acceptance Scenarios**:

1. **Given** one project and eight others, **When** the skill runs, **Then** one comparison is sealed and one report is rendered.
2. **Given** one part of the work that fails twice, **When** the report is rendered, **Then** it names the part and the reason.
3. **Given** a sealed comparison and no person, **When** the run ends, **Then** the gaps stay open and nothing is proposed.
4. **Given** a host that cannot start agents, **When** the skill runs, **Then** it gives the same report from one agent.

### Edge Cases

- A subject path does not exist: the skill asks for the right one.
- The call budget ends: open parts end with a reason.
- Two agents find the same fact: it is stored once.

- A page states a number without its conditions: the number is shown and not ranked.
- A licence is missing: nothing may be copied from that project.
- A run stops halfway: the next run resumes the open comparison.

## Requirements

- **FR-001**: One run compares one project with 1 to 32 others at six levels. Rows: `US-COMPARATIVE-ANALYSIS-R001`, `US-COMPARATIVE-ANALYSIS-R001.1`, `US-COMPARATIVE-ANALYSIS-R001.2`, `US-COMPARATIVE-ANALYSIS-R001.3`, `US-COMPARATIVE-ANALYSIS-R001.4`.
- **FR-002**: Every claim names its source and date. Rows: `US-COMPARATIVE-ANALYSIS-R002`.
- **FR-003**: Code is absorbed only when its licence allows it. Rows: `US-COMPARATIVE-ANALYSIS-R003`.
- **FR-004**: The report is rendered from one sealed record. Rows: `US-COMPARATIVE-ANALYSIS-R004`.
- **FR-005**: A person decides each gap. Rows: `US-COMPARATIVE-ANALYSIS-R005`.
- **FR-006**: A later run shows what changed. Rows: `US-COMPARATIVE-ANALYSIS-R006`.
- **FR-007**: Many subjects are compared in parallel over one record. Rows: `US-COMPARATIVE-ANALYSIS-R007`, `US-COMPARATIVE-ANALYSIS-R007.1`, `US-COMPARATIVE-ANALYSIS-R007.2`, `US-COMPARATIVE-ANALYSIS-R007.3`, `US-COMPARATIVE-ANALYSIS-R007.4`, `US-COMPARATIVE-ANALYSIS-R007.5`, `US-COMPARATIVE-ANALYSIS-R007.6`, `US-COMPARATIVE-ANALYSIS-R007.7`.
- **FR-008**: A part that fails is named. Rows: `US-COMPARATIVE-ANALYSIS-R008`.
- **FR-009**: The report does not depend on the number of agents. Rows: `US-COMPARATIVE-ANALYSIS-R009`.
- **FR-010**: The catalog holds one comparison skill. Rows: `US-COMPARATIVE-ANALYSIS-R010`.

## Success Criteria

- **SC-001**: Every cell of the report resolves to a source with a date. Rows: `US-COMPARATIVE-ANALYSIS-R002`, `US-COMPARATIVE-ANALYSIS-R004`.
- **SC-002**: No proposal exists without the decision of a person. Rows: `US-COMPARATIVE-ANALYSIS-R005`.
- **SC-003**: Every subject and level is covered by a finding or a reason. Rows: `US-COMPARATIVE-ANALYSIS-R007.5`, `US-COMPARATIVE-ANALYSIS-R008`.
- **SC-004**: Equal findings give equal reports. Rows: `US-COMPARATIVE-ANALYSIS-R009`.

## Assumptions

- The platform is reachable. Without it the skill stops and says so.
- A host that starts agents can run six of them at the same time.

## Why a new spec

No other spec owns the comparison skill. The engine record is owned by `MEDULLA-DECISION-ENGINE-R707.7`.

## Scope and interfaces

In scope: the steps, scripts and references of the skill, the split of the work into parts and the handling of a failed part.

Out of scope: the record, the classes and the licence table (medulla), the run loop (meristem), schedules (arbora) and benchmarks.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `US-COMPARATIVE-ANALYSIS-R001` | plan.md "Phase 1: Design" | T-R001 | |
| FR-002 | `US-COMPARATIVE-ANALYSIS-R002` | plan.md "Phase 1: Design" | T-R002 | |
| FR-003 | `US-COMPARATIVE-ANALYSIS-R003` | plan.md "Phase 1: Design" | T-R003 | |
| FR-004 | `US-COMPARATIVE-ANALYSIS-R004` | plan.md "Phase 1: Design" | T-R004 | |
| FR-005 | `US-COMPARATIVE-ANALYSIS-R005` | plan.md "Phase 1: Design" | T-R005 | |
| FR-006 | `US-COMPARATIVE-ANALYSIS-R006` | plan.md "Phase 1: Design" | T-R006 | |
| FR-007 | `US-COMPARATIVE-ANALYSIS-R007` | plan.md "Phase 1: Design" | T-R007 | |
| FR-008 | `US-COMPARATIVE-ANALYSIS-R008` | plan.md "Phase 1: Design" | T-R008 | |
| FR-009 | `US-COMPARATIVE-ANALYSIS-R009` | plan.md "Phase 1: Design" | T-R009 | |
| FR-010 | `US-COMPARATIVE-ANALYSIS-R010` | plan.md "One skill" | T-R010 | |
