# US-REMOVING-TO-HYPERFRAMES — Port Remotion/Motion Canvas/Three.js/etc. into HyperFrames

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/remotion-to-hyperframes/`
Part: skills.library — Skill library
Depends-on: HyperFrames CLI, FFmpeg, Python (lint_source.py).
Code: `tests/test_remotion_to_hyperframes.py`

## User Scenarios & Testing

### User Story 1 - Import video code into HyperFrames and verify frame by frame (Priority: P1)

A creative needs to bring existing video code or footage into HyperFrames and verify it frame by frame against the original: Remotion, Motion Canvas, Lottie, Three.js, p5.js, canvas, plain HTML/CSS animation, or renders from Manim, After Effects, or Blender.

**Acceptance Scenarios**.

1. **Given** a source project, **When** the creative loads remotion-to-hyperframes, **Then** it classifies the source (native/hosted/media), translates (for Remotion: run lint_source.py, block on useState/useReducer/useEffect/async metadata/React UI kits, warn on delayRender/useMemo/custom hooks), translates to HyperFrames contract (one sub-composition per scene, times in seconds, asset paths root-relative, vars/data-variable-values), compares frame by frame (npx hyperframes diff --at t,… for sampling, render and npx hyperframes diff for every frame: SSIM, worst cell, cuts, worst moments sheet), and writes TRANSLATION_NOTES.md for anything that didn't translate cleanly.

## Edge Cases

- Lint block detected: host the blocker or refactor it out.
- Frame diff SSIM below threshold: investigate and fix.
- Warning found: note in TRANSLATION_NOTES.md.

## Requirements

- **FR-001**: The workflow invokes ten steps. Rows: `US-REMOVING-TO-HYPERFRAMES-R001`, `US-REMOVING-TO-HYPERFRAMES-R001.1` to `.10`.
- **FR-002**: The workflow enforces frame-by-frame verification. Rows: `US-REMOVING-TO-HYPERFRAMES-R002`.
- **FR-003**: The workflow classifies sources as native/hosted/media. Rows: `US-REMOVING-TO-HYPERFRAMES-R003`.

## Success Criteria

- **SC-001**: The workflow translates, verifies, and documents. Rows: `US-REMOVING-TO-HYPERFRAMES-R001.1` through `.10`.
- **SC-002**: Frame-by-frame verification is performed. Rows: `US-REMOVING-TO-HYPERFRAMES-R002`.

## Assumptions

- HyperFrames CLI is installed and accessible.
- Source project is accessible at the provided path.
- FFmpeg and Python are available.

## Why a new spec

No spec owns the remotion-to-hyperframes skill that ports Remotion/Motion Canvas/etc. into HyperFrames.

## Scope and interfaces

In scope: the remotion-to-hyperframes skill and its ten steps.

Out of scope: the individual source projects, the HyperFrames contract, and the translation notes.
