# US-SLIDESHOW — Build HyperFrames presentations with slides, fragments, hotspots, speaker notes

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/slideshow/`
Part: skills.library — Skill library
Depends-on: HyperFrames CLI (present), HyperFrames composition contract.
Code: `tests/test_slideshow.py`

## User Scanners & Testing

### User Story 1 - Build a HyperFrames slideshow for live presentation (Priority: P1)

A creative needs to build a HyperFrames slideshow to present live — slides, fragment reveals, branching hotspots, and presenter mode with speaker notes — served by hyperframes present, or turn an existing page into one.

**Acceptance Scenarios**.

1. **Given** a slide deck or presentation, **When** the creative loads slideshow, **Then** it creates a HyperFrames slideshow (each slide is a top-level scene: data-composition-id, data-start, data-duration, data-label, data-width, data-height), writes the JSON island (slides with sceneId/notes/fragments/hotspots), and serves with npx hyperframes present.

## Edge Cases

- JSON island malformed: fix and retry.
- HyperFrames present fails: check composition and retry.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-SLIDESHOW-R001`, `US-SLIDESHOW-R001.1` to `.5`.
- **FR-002**: The workflow enforces the JSON island contract. Rows: `US-SLIDESHOW-R002`.
- **FR-003**: The workflow supports fragments and hotspots. Rows: `US-SLIDESHOW-R003`.

## Success Criteria

- **SC-001**: The workflow creates slides, fragments, hotspots, and serves. Rows: `US-SLIDESHOW-R001.1` through `.5`.
- **SC-002**: JSON island is written per composition. Rows: `US-SLIDESHOW-R002`.

## Assumptions

- HyperFrames CLI is installed and accessible.
- HyperFrames present is available.

## Why a new spec

No spec owns the slideshow skill that builds HyperFrames presentations.

## Scope and interfaces

In scope: the slideshow skill and its five steps.

Out of scope: the individual slides, the HyperFrames CLI, and the presentation content.
