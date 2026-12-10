# US-STYLE-SAMPLING — Make a new episode in a proven video style

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/style-sampling/`
Part: skills.library — Skill library
Depends-on: HyperFrames Pro CLI, HeyGen (voice/face), five style templates.
Code: `tests/test_style_sampling.py`

## User Scenarios & Testing

### User Story 1 - Sample a video style template to make a new episode (Priority: P1)

A creative needs to make a new episode in a proven video style: Collage Explainer (American policy/history), Finance Explainer (Chinese economy/finance), Animated Science Explainer, 3D Brand Explainer, 3D True Crime — on a new topic in the person's voice and face.

**Acceptance Scenarios**.

1. **Given** a style template and a topic, **When** the creative loads style-sampling, **Then** it runs auth status, shows the five templates as a short list (name, what it makes, what they bring), names the one that fits their topic if any, waits for their pick, runs the template (collage-explainer/finance-explainer/animated-science-explainer/3d-brand-explainer/3d-true-crime), and produces the episode.

## Edge Cases

- Style doesn't fit any of five: offer reverse-any-video or hyperframes from reference.
- Not signed in: tell user to sign in.
- Credit limit changed: ask user whether limit still holds.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-STYLE-SAMPLING-R001`, `US-STYLE-SAMPLING-R001.1` to `.4`.
- **FR-002**: The workflow enforces the five template selection. Rows: `US-STYLE-SAMPLING-R002`.
- **FR-003**: The workflow enforces auth status before any template run. Rows: `US-STYLE-SAMPLING-R003`.

## Success Criteria

- **SC-001**: The workflow selects a template and produces an episode. Rows: `US-STYLE-SAMPLING-R001.1` through `.4`.
- **SC-002**: Auth status is checked before running. Rows: `US-STYLE-SAMPLING-R003`.

## Assumptions

- HyperFrames Pro CLI is installed and accessible.
- HeyGen is available for voice/face.

## Why a new spec

No spec owns the style-sampling skill that makes new episodes in proven video styles.

## Scope and interfaces

In scope: the style-sampling skill and its four steps across five template options.

Out of scope: the individual style templates, the HyperFrames Pro CLI, and the HeyGen service.
