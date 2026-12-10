# US-MARP-PRESENTATIONS — Create professional Marp presentation slides using Markdown

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DOCS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/marp-presentations/`
Part: skills.library — Skill library
Depends-on: Marp CLI, Markdown-to-slides framework.
Code: `tests/test_marp_presentations.py`

## User Scanners & Testing

### User Story 1 - Create professional Marp presentations with Markdown (Priority: P1)

A developer needs to create professional, visually appealing presentations using Marp — a Markdown-to-slides framework. Every Marp file is a plain .md file rendered into beautiful slides.

**Acceptance Scanners**.

1. **Given** a presentation topic, ** When** the developer loads marp-presentations, ** Then** it selects the appropriate theme (technical/developer: tech or dark; business/corporate: business), writes the presentation as a plain .md file with Marp frontmatter (-- marp: true --), and renders slides (Marp CLI).

## Edge Cases

- Marp CLI not installed: install and retry.
- Markdown rendering fails: check syntax and retry.
- Theme not available: use default theme.

## Requirements

- **FR-001**: The workflow supports theme selection for technical and business presentations. Rows: `US-MARP-PRESENTATIONS-R001`, `US-MARP-PRESENTATIONS-R001.1` to `.2`.
- **FR-002**: The workflow enforces plain .md file output. Rows: `US-MARP-PRESENTATIONS-R002`.
- **FR-003**: The workflow does not create web-based interactive presentations (use web-artifacts instead). Rows: `US-MARP-PRESENTATIONS-R003`.

## Success Criteria

- **SC-001**: The workflow selects theme and renders slides. Rows: `US-MARP-PRESENTATIONS-R001.1` through `.2`.
- **SC-002**: Plain .md file output is enforced. Rows: `US-MARP-PRESENTATIONS-R002`.

## Assumptions

- Marp CLI is installed and accessible.

## Why a new spec

No spec owns the marp-presentations skill that creates professional Marp presentations.

## Scope and interfaces

In scope: the marp-presentations skill and its theme selection + rendering.

Out of scope: the individual presentations, the Marp CLI, and the Markdown output.
