# US-HYPERFRAMES — Render HTML to video with HyperFrames

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/hyperframes/`
Part: skills.library — Skill library
Depends-on: HyperFrames CLI (npx hyperframes), FFmpeg, HTML/CSS/GSAP.
Code: `tests/test_hyperframes.py`

## User Scenarios & Testing

### User Story 1 - Make, edit, animate, or render any video with HyperFrames (Priority: P1)

A creative needs to use HyperFrames to make, edit, animate, or render any video — launch films, explainers, music videos, charts, maps, vertical clips, title cards, captions, overlays — by reading the render contract, work loop, and what each kind of video needs.

**Acceptance Scanners**.

1. **Given** a video request, **When** the creative loads hyperframes, **Then** it initializes (npx hyperframes init, --skip-skills --skill=hyperframes), checks usage (npx hyperframes usage --json), writes the composition (index.html with compositions/, assets/), checks with npx hyperframes check --json, previews with npx hyperframes preview or snapshot, and renders with npx hyperframes render.

### User Story 2 - Enforce the render contract (Priority: P1)

The workflow enforces 12 rules: clip classes/data-start/data-duration, root data-duration, timeline registration, no Date.now()/unseeded Math.random()/network/fetches/timers/repeat:-1, no display/visibility/autoAlpha on .clip, no CSS transform on GSAP elements, no play()/pause()/seek media, audio id requirements, bundled fonts only, asset paths, media treatments via media-treatment (not CSS filters), scene file templates.

**Acceptance Scenarios**.

1. **Given** the hyperframes skill text, **When** the test reads the Contract section, **Then** it finds all 12 contract rules explicitly listed.

## Edge Cases

- Check fails: fix based on Fix: line in npx hyperframes check output.
- Render fails: check composition and retry.
- Usage limit reached: inform user and stop.

## Requirements

- **FR-001**: The workflow invokes seventeen steps. Rows: `US-HYPERFRAMES-R001`, `US-HYPERFRAMES-R001.1` to `.17`.
- **FR-002**: The workflow enforces the 12-rule render contract. Rows: `US-HYPERFRAMES-R002`.
- **FR-003**: The workflow uses registry before hand-building. Rows: `US-HYPERFRAMES-R003`.

## Success Criteria

- **SC-001**: The workflow initializes, writes, checks, previews, and renders. Rows: `US-HYPERFRAMES-R001.1` through `.17`.
- **SC-002**: All 12 contract rules are enforced. Rows: `US-HYPERFRAMES-R002`.

## Assumptions

- HyperFrames CLI and FFmpeg are installed and accessible.
- Node.js 22+ is available.

## Why a new spec

No spec owns the hyperframes skill that renders HTML to video with the HyperFrames framework.

## Scope and interfaces

In scope: the hyperframes skill, its seventeen steps, and the 12-rule render contract.

Out of scope: the individual video compositions, the HyperFrames CLI, and the registry.
