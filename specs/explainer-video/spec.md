# US-EXPLAINER-VIDEO — Narrated animated explainer video production

Part: skills — Universal Skills

Owner: universal-skills.

## Delivery mapping

Component: `universal_skills/skills/explainer-video/`
Depends-on: a local video encoder, a headless browser for the renderer, an image library, a free local voice.
Code: `tests/test_explainer_video.py`

## User Scenarios & Testing

### User Story 1 - Produce an animated explainer from a topic (Priority: P1)

An agent holds a topic and a length. It wants one skill that turns the topic into a
short narrated animated video: script, voice, scenes, mix and master file.

**Acceptance Scenarios**.

1. **Given** a topic, **When** the agent loads `explainer-video`, **Then** the skill
   scaffolds a narration script, synthesizes a local voice, times every beat to a
   word, and renders a beat-synced MP4 with mixed audio.
2. **Given** a map topic, **When** the agent stitches tiles and fetches archival
   photos, **Then** the map scene template drives the same beat table, and every
   fetched asset carries a license record.

### User Story 2 - Use a paid voice without embedding it (Priority: P2)

A person has a paid cloud voice. They want the skill to use it without the skill
holding any key.

**Acceptance Scenarios**.

1. **Given** a narration file recorded by any service, **When** the agent passes
   `--narration`, **Then** the skill times the track and never reads, stores or
   embeds a credential.

## Edge Cases

- No local voice is installed: the engine hint names the install command; the
  run stops non-zero instead of synthesizing silence.
- A tile config asks for more tiles than the cap: the run refuses and names the
  zoom level to lower or the bounds to shrink.
- A photo search returns only non-free licenses: the fetch refuses the asset and
  the ledger records nothing for it.
- A scene path tries to leave the project root: the render server refuses it.
- A supplied narration file is not readable PCM: the run converts it through
  a local video encoder or stops with the file it names.
- A diagram zoom cannot find a window that cuts only between elements: the
  window widens, shifts or zooms out until every element sits fully inside
  or fully outside the viewport.
- A catalogue holds no chain whose painted window involves the repository
  and joins without gaps: the chain scene is dropped rather than painted.
- The wheelhouse holds no artifact for an install command: the fresh
  environment install refuses by name instead of falling back to the build
  environment.

## Requirements

- **FR-001**: The catalog carries one atomic skill for narrated explainer production. Rows: `US-EXPLAINER-VIDEO-R001`.
- **FR-002**: Narration yields a deterministic, measured beat table. Rows: `US-EXPLAINER-VIDEO-R002`, `US-EXPLAINER-VIDEO-R003`.
- **FR-003**: The mixer paces the voice and renders a seeded bed. Rows: `US-EXPLAINER-VIDEO-R004`.
- **FR-004**: Map assets are bounded, wrapped, attributed and license-recorded. Rows: `US-EXPLAINER-VIDEO-R005`, `US-EXPLAINER-VIDEO-R006`.
- **FR-005**: Rendering and scene templates are deterministic, local and safe. Rows: `US-EXPLAINER-VIDEO-R007`, `US-EXPLAINER-VIDEO-R008`.
- **FR-006**: The scripts keep a safe posture. Rows: `US-EXPLAINER-VIDEO-R009`.
- **FR-007**: The production path runs offline end to end. Rows: `US-EXPLAINER-VIDEO-R010`.
- **FR-008**: The audit gate refuses leaking scene text and caption overlap. Rows: `US-EXPLAINER-VIDEO-R016`, `US-EXPLAINER-VIDEO-R017`.
- **FR-009**: Repository scenes read at 1080p and paint what the narration names. Rows: `US-EXPLAINER-VIDEO-R018`, `US-EXPLAINER-VIDEO-R019`, `US-EXPLAINER-VIDEO-R020`, `US-EXPLAINER-VIDEO-R021`.
- **FR-010**: Every on-screen number is grounded in the repository at render time. Rows: `US-EXPLAINER-VIDEO-R022`.
- **FR-011**: The diagram zoom cuts only between elements and its source label keeps a reserved corner. Rows: `US-EXPLAINER-VIDEO-R024`, `US-EXPLAINER-VIDEO-R025`.
- **FR-012**: A chain scene shows only joinable chains involving the repository, and a terminal scene shows a real install from a fresh environment. Rows: `US-EXPLAINER-VIDEO-R026`, `US-EXPLAINER-VIDEO-R027`.
- **FR-013**: The build driver assembles the repository video and gates it before the audit. Rows: `US-EXPLAINER-VIDEO-R028`.

## Success Criteria

- **SC-001**: The skill passes the catalog frontmatter, atomicity and budget gates. Rows: `US-EXPLAINER-VIDEO-R001`.
- **SC-002**: A beat table is a pure function of the script and the audio; reruns give equal bytes. Rows: `US-EXPLAINER-VIDEO-R002`, `US-EXPLAINER-VIDEO-R003`.
- **SC-003**: No fetched media reaches a render without a license record. Rows: `US-EXPLAINER-VIDEO-R005`, `US-EXPLAINER-VIDEO-R006`.
- **SC-004**: A frame is a pure function of time; the render replays identically. Rows: `US-EXPLAINER-VIDEO-R007`, `US-EXPLAINER-VIDEO-R008`.
- **SC-005**: The offline CLI run writes a beat table with no network and no voice engine. Rows: `US-EXPLAINER-VIDEO-R010`.
- **SC-006**: An audit sheet that passes carries no host path, home directory or private name, and no content under its caption. Rows: `US-EXPLAINER-VIDEO-R016`, `US-EXPLAINER-VIDEO-R017`, `US-EXPLAINER-VIDEO-R023`.
- **SC-007**: A repository video's code, counts and tool claims name real repository artifacts. Rows: `US-EXPLAINER-VIDEO-R020`, `US-EXPLAINER-VIDEO-R022`.
- **SC-008**: A diagram frame never slices an element at its edge, its source label intersects nothing, and its chain frames show only joinable chains. Rows: `US-EXPLAINER-VIDEO-R024`, `US-EXPLAINER-VIDEO-R025`, `US-EXPLAINER-VIDEO-R026`.
- **SC-009**: A terminal frame shows a real install with the published version from a fresh environment. Rows: `US-EXPLAINER-VIDEO-R027`.

## Assumptions

- A local video encoder and a headless browser are installed on the rendering
  host; the skill names both in its failure hints and installs nothing itself.
- The free local voice is a system voice command or an importable local engine;
  paid voices arrive only as user-supplied audio files.
- Tile and media endpoints keep their own terms; the skill records attribution
  and licenses instead of redistributing the media.

## Why a new spec

Searched `git grep -n "video\|animation\|narration\|tts\|render\|map" -- specs`
in this repository. `US-CREATIVE-MEDIA` owns asset manipulation (GIFs, clips,
conversions) and `US-CONTENT` owns catalog serving; the vendored video-framework
skills own framework rendering but are pinned upstream content, not this
repository's. No spec owns producing a finished narrated animated explainer from
a topic with free local defaults.

## Scope and interfaces

In scope: the `explainer-video` skill, its scripts, its scene templates, its
asset ledger and its bound tests.

Out of scope: the video-framework skills, the rendered media itself, any served
operation, and any workflow that groups this skill with others.
