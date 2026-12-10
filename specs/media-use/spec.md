# US-MEDIA-USE — Get or make media for HyperFrames videos (music, SFX, images, voice, avatar, grades)

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CREATIVE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/media-use/`
Part: skills.library — Skill library
Depends-on: HyperFrames CLI (media-use resolve), HeyGen, local tools (MusicGen, Kokoro, FLUX, Parakeet, whisper).
Code: `tests/test_media_use.py`

## User Scenarios & Testing

### User Story 1 - Resolve or create any media asset for a HyperFrames video (Priority: P1)

A creative needs to get or make any media for a HyperFrames video: music, sound effects, images, icons, logos, voiceover, avatar, generated video, transcripts, cutouts, color grades and looks — with HeyGen or free local tools. Media lands as a local file in the project's assets/ with a ledger record.

**Acceptance Scanners**.

1. **Given** a media need, **When** the creative loads media-use, **Then** it resolves (npx hyperframes media-use resolve --type <type> --intent "<what you need>" --project <dir>, prints resolved <id> → <path>), lists candidates (npx hyperframes media-use --candidates), and adopts the best fit from HeyGen catalog (10k+ music tracks, 75k+ images), generated media, or local tools.

## Edge Cases

- Not signed in: tell user to sign in, wait for confirmation.
- Local tools not installed: use HeyGen or inform user.
- Resolve fails: retry with different intent or type.

## Requirements

- **FR-001**: The workflow supports nine media types. Rows: `US-MEDIA-USE-R001`, `US-MEDIA-USE-R001.1` to `.9`.
- **FR-002**: The workflow enforces HeyGen sign-in before catalog access. Rows: `US-MEDIA-USE-R002`.
- **FR-003**: The workflow uses local tools only when the person asks. Rows: `US-MEDIA-USE-R003`.

## Success Criteria

- **SC-001**: The workflow resolves or creates media across all types. Rows: `US-MEDIA-USE-R001.1` through `.9`.
- **SC-002**: HeyGen sign-in is checked before catalog access. Rows: `US-MEDIA-USE-R002`.

## Assumptions

- HyperFrames CLI is installed and accessible.
- HeyGen is available (signed in or not).
- Local tools are optional (MusicGen, Kokoro, FLUX, Parakeet, whisper).

## Why a new spec

No spec owns the media-use skill that resolves or creates media assets for HyperFrames videos.

## Scope and interfaces

In scope: the media-use skill and its nine media types.

Out of scope: the individual media assets, the HeyGen service, and the local tools.
