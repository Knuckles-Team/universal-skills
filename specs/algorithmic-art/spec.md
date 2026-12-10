# US-ALGORITHMIC-ART — Create generative algorithmic art with p5.js

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/algorithmic-art/`
Part: skills.library — Skill library
Depends-on: p5.js, HTML Canvas.
Code: `tests/test_algorithmic_art.py`

## User Scenarios & Testing

### User Story 1 - Define philosophy and implement p5.js generative art (Priority: P1)

A creative needs to create gallery-quality generative algorithmic art: define a computational philosophy, implement it in p5.js with seeded randomness, and output a self-contained interactive HTML artifact.

**Acceptance Scenarios**.

1. **Given** a creative direction, **When** the artist loads algorithmic-art, **Then** it defines an algorithmic philosophy (computational process, randomness/noise/emergence, particle behaviors, temporal evolution — 4–6 paragraphs), implements in p5.js (seeded randomness, interactive HTML), and outputs a self-contained HTML artifact.

## Edge Cases

- Philosophy not defined: ask user for direction.
- p5.js implementation fails: retry with different approach.
- HTML artifact empty: check code and retry.

## Requirements

- **FR-001**: The workflow invokes seven steps. Rows: `US-ALGORITHMIC-ART-R001`, `US-ALGORITHMIC-ART-R001.1` to `.7`.
- **FR-002**: The workflow enforces computational philosophy before code. Rows: `US-ALGORITHMIC-ART-R002`.
- **FR-003**: The workflow outputs self-contained HTML. Rows: `US-ALGORITHMIC-ART-R003`.

## Success Criteria

- **SC-001**: The workflow defines philosophy, implements, and outputs HTML. Rows: `US-ALGORITHMIC-ART-R001.1` through `.7`.
- **SC-002**: Philosophy precedes code implementation. Rows: `US-ALGORITHMIC-ART-R002`.

## Assumptions

- p5.js is available.
- The HTML artifact is rendered in a browser.

## Why a new spec

No spec owns the algorithmic-art skill that creates generative algorithmic art with p5.js.

## Scope and interfaces

In scope: the algorithmic-art skill and its seven steps.

Out of scope: the individual p5.js code, the HTML artifact, and the computational philosophy.
