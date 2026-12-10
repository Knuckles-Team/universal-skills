# US-USER-RESEARCH — Conduct user discovery, qualitative research, and persona development

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `RESEARCH-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/user-research/`
Part: skills.library — Skill library
Depends-on: interview-guide.md, jtbd.md, personas.md, memo.md templates.
Code: `tests/test_user_research.py`

## User Scanners & Testing

### User Story 1 - Conduct user discovery and create personas with JTBD and journey maps (Priority: P1)

A researcher needs to conduct user discovery, qualitative research, and persona development: write interview guides, draft job statements, build proto-personas and journey maps, and synthesize findings into a memo with themes, quotes, and confidence scores.

**Acceptance Scanners**.

1. **Given** a research topic, ** When** the researcher loads user-research, ** Then** it writes the interview guide to research/interview-guide.md (Hypothesis/Screener/Opening/Focus Areas/Closing — grep prints at least 5), drafts job statements in research/jtbd.md (When I [situation], I want to [motivation], so I can [expected outcome] — grep -c "When I" counts jobs), builds proto-personas and journey map in research/personas.md (grep -n -E "Top Goals|Top Frustrations|Phases" lists every persona and journey phases), and synthesizes the memo in research/memo.md (grep -c -i "confidence" >= 1, every theme cites a quote).

## User Scanners & Testing

### Failure Recovery

- Interview guide missing fields: add missing sections.
- JTBD statements missing "When I": reformat.
- Personas missing Top Goals/Phases: review interview notes and retry.

## Requirements

- **FR-001**: The workflow invokes four documentation steps. Rows: `US-USER-RESEARCH-R001`, `US-USER-RESEARCH-R001.1` to `.4`.
- **FR-002**: The workflow enforces interview-guide.md with 5 required sections. Rows: `US-USER-RESEARCH-R002`.
- **FR-003**: The workflow enforces every theme cites a quote. Rows: `US-USER-RESEARCH-R003`.

## Success Criteria

- **SC-001**: The workflow writes interview guide, drafts JTBD, builds personas, and synthesizes memo. Rows: `US-USER-RESEARCH-R001.1` through `.4`.
- **SC-002**: Interview guide has all 5 required sections. Rows: `US-USER-RESEARCH-R002`.

## Assumptions

- The research/ directory is writable.

## Why a new spec

No spec owns the user-research skill that conducts user discovery and persona development.

## Scope and interfaces

In scope: the user-research skill and its four documentation steps.

Out of scope: the individual interview notes, the personas, and the research directory.
