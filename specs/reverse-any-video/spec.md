# US-REVERSE-ANY-VIDEO — Rebuild any video as an editable HyperFrames project

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/reverse-any-video/`
Part: skills.library — Skill library
Depends-on: HyperFrames Pro CLI (npx hyperframes reverse), FFmpeg, HyperFrames media-use.
Code: `tests/test_reverse_any_video.py`

## User Scursors & Testing

### User Story 1 - Reverse any video into an editable HyperFrames project (Priority: P1)

A creative needs to rebuild any video file as an editable HyperFrames project — motion graphics, talking heads, live action, or AI-generated footage — checked against the original frame by frame. The result is a HyperFrames project whose render matches the original frame for frame and stays editable.

**Acceptance Scenarios**.

1. **Given** a video file, **When** the creative loads reverse-any-video, **Then** it starts the reverse (npx hyperframes reverse start <video> --dir <project>), probes the video (root size, data-fps, duration = frames/fps, measure cuts with frame timestamps), copies the original sound as one <audio> over the whole film (all clips muted), reads consecutive frames at cuts/transitions, rebuilds components in HTML, cuts sub-assets on their own box, re-shots people with HeyGen, compares frame by frame (npx hyperframes diff --at t,…), and renders and diffs against the original (SSIM, worst cell, cuts, worst moments).

### User Story 2 - Enforce reverse is a Pro feature (Priority: P1)

The workflow enforces HyperFrames Pro — if reverse refuses, give the upgrade link and fix to run themselves.

**Acceptance Scenarios**.

1. **Given** the reverse refuses, **When** the test reads the workflow, **Then** it finds the explicit "give the person its upgrade link and fix" requirement.

## Edge Cases

- Reverse refuses: give upgrade link, ask to fix and retry.
- Auth not signed in: auth status first, sign in if needed.
- Credit limit: ask user whether limit still holds.

## Requirements

- **FR-001**: The workflow invokes twelve steps. Rows: `US-REVERSE-ANY-VIDEO-R001`, `US-REVERSE-ANY-VIDEO-R001.1` to `.12`.
- **FR-002**: The workflow enforces HyperFrames Pro. Rows: `US-REVERSE-ANY-VIDEO-R002`.
- **FR-003**: The workflow enforces frame-by-frame verification. Rows: `US-REVERSE-ANY-VIDEO-R003`.

## Success Criteria

- **SC-001**: The workflow probes, copies sound, rebuilds, and verifies. Rows: `US-REVERSE-ANY-VIDEO-R001.1` through `.12`.
- **SC-002**: HyperFrames Pro is enforced. Rows: `US-REVERSE-ANY-VIDEO-R002`.

## Assumptions

- HyperFrames Pro CLI is installed and accessible.
- FFmpeg is available.
- HeyGen is available for re-shooting people.

## Why a new spec

No spec owns the reverse-any-video skill that rebuilds any video as an editable HyperFrames project.

## Scope and interfaces

In scope: the reverse-any-video skill and its twelve steps.

Out of scope: the individual video files, the HyperFrames Pro CLI, and the HeyGen service.
