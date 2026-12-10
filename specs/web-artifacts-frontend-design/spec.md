# US-WEB-ARTIFACTS-FRONTEND-DESIGN — Create distinctive production-grade frontend interfaces

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/web-artifacts-frontend-design/`
Part: skills.library — Skill library
Depends-on: DESIGN-BRIEF.md, HTML/CSS/JS/React/Vue templates.
Code: `tests/test_web_artifacts_frontend_design.py`

## User Scanners & Testing

### User Story 1 - Build distinctive frontend interfaces with bold aesthetic direction (Priority: P1)

A developer needs to create distinctive, production-grade frontend interfaces that avoid generic "AI slop" aesthetics: write an aesthetic brief, commit to a bold aesthetic direction, and implement working code with exceptional attention to detail.

**Acceptance Scanners**.

1. **Given** a frontend requirement, ** When** the developer loads web-artifacts-frontend-design, ** Then** it writes the aesthetic brief to DESIGN-BRIEF.md (Purpose, Tone, Constraints, Differentiation — grep prints 4), commits to a bold aesthetic direction (brutally minimal, maximalist, retro-futuristic, organic, luxury, playful, editorial, brutalist, art deco, soft/pastel, industrial, etc.), implements working code (HTML/CSS/JS, React, Vue, etc.), and delivers production-grade, visually striking, cohesive, and meticulously refined output.

## Edge Cases

- DESIGN-BRIEF.md has fewer than 4 fields: add missing fields and retry.
- Implementation not distinctive: revise the aesthetic direction and retry.
- Code not functional: fix and re-test.

## Requirements

- **FR-001**: The workflow invokes one step: write aesthetic brief. Rows: `US-WEB-ARTIFACTS-FRONTEND-DESIGN-R001`, `US-WEB-ARTIFACTS-FRONTEND-DESIGN-R001.1` to `.1`.
- **FR-002**: The workflow enforces DESIGN-BRIEF.md with all four fields. Rows: `US-WEB-ARTIFACTS-FRONTEND-DESIGN-R002`.
- **FR-003**: The workflow commits to a bold aesthetic direction. Rows: `US-WEB-ARTIFACTS-FRONTEND-DESIGN-R003`.

## Success Criteria

- **SC-001**: The workflow writes DESIGN-BRIEF.md and implements working code. Rows: `US-WEB-ARTIFACTS-FRONTEND-DESIGN-R001.1` through `.1`.
- **SC-002**: DESIGN-BRIEF.md has all four required fields. Rows: `US-WEB-ARTIFACTS-FRONTEND-DESIGN-R002`.

## Assumptions

- The output is a working web interface (HTML/CSS/JS, React, or Vue).

## Why a new spec

No spec owns the web-artifacts-frontend-design skill that creates distinctive production-grade frontend interfaces.

## Scope and interfaces

In scope: the web-artifacts-frontend-design skill and its aesthetic brief step.

Out of scope: the individual designs, the DESIGN-BRIEF.md file, and the implemented code.
