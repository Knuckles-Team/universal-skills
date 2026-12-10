# US-WEBSITE-BUILDER — Build high-fidelity, cinematic landing pages (1:1 Pixel Perfect)

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `WEBDEV-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/website-builder/`
Part: skills.library — Skill library
Depends-on: AskUserQuestion, React/Tailwind/GSAP templates, design presets A-D.
Code: `tests/test_website_builder.py`

## User Scanners & Testing

### User Story 1 - Build pixel-perfect cinematic landing pages (Priority: P1)

A developer needs to act as a World-Class Senior Creative Technologist and build high-fidelity, cinematic "1:1 Pixel Perfect" landing pages: discover the strategic context (problem space, success metrics, target persona), ask exactly 4 questions via AskUserQuestion, then build the full site from the answers.

**Acceptance Scanners**.

1. **Given** a website build request, ** When** the developer loads website-builder, ** Then** it discovers the context (problem space, success metrics, target persona, key value propositions, primary CTA), asks exactly 4 questions in one AskUserQuestion call (brand name/purpose, aesthetic direction from presets A-D, 3 key value propositions, primary visitor action), and builds the full site from the answers (React/Tailwind/GSAP, cinematic design, no generic AI patterns).

## Edge Cases

- AskUserQuestion fails: retry with different format.
- Aesthetic preset not available: ask user to choose from available presets.
- Build fails: check dependencies and retry.

## Requirements

- **FR-001**: The workflow invokes four steps: discover, ask 4 questions, build site, deploy. Rows: `US-WEBSITE-BUILDER-R001`, `US-WEBSITE-BUILDER-R001.1` to `.4`.
- **FR-002**: The workflow asks exactly 4 questions in one AskUserQuestion call. Rows: `US-WEBSITE-BUILDER-R002`.
- **FR-003**: The workflow eradicates generic AI patterns. Rows: `US-WEBSITE-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow discovers, asks, builds, and deploys the site. Rows: `US-WEBSITE-BUILDER-R001.1` through `.4`.
- **SC-002**: Exactly 4 questions are asked in one call. Rows: `US-WEBSITE-BUILDER-R002`.

## Assumptions

- AskUserQuestion tool is available.
- React/Tailwind/GSAP are available for building.

## Why a new spec

No spec owns the website-builder skill that builds pixel-perfect cinematic landing pages.

## Scope and interfaces

In scope: the website-builder skill and its four steps.

Out of scope: the individual landing pages, the design presets, and the React/Tailwind/GSAP stack.
