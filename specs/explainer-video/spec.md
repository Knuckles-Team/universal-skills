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

### User Story 3 - Explain a project to a stranger (Priority: P1)

A maintainer wants a film that somebody who never heard of the project enjoys,
understands and can retell.

**Acceptance Scenarios**.

1. **Given** a brief with one case and sourced facts, **When** the agent makes the
   film, **Then** every sentence has a drawn event, the gates pass, and three cold
   viewers answer the questions of the brief.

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
- The use-case catalogue lacks the case of a film: the brief says what the
  catalogue needs, and the film uses the project's own demo data.
- A film changes after its gates: the master refuses until they pass again.

## Requirements

- **FR-001**: The catalog carries one atomic skill for narrated explainer production. Rows: `US-EXPLAINER-VIDEO-R001`.
- **FR-002**: Narration yields a deterministic, measured beat table. Rows: `US-EXPLAINER-VIDEO-R002`, `US-EXPLAINER-VIDEO-R003`.
- **FR-003**: The mixer paces the voice and renders a seeded bed. Rows: `US-EXPLAINER-VIDEO-R004`.
- **FR-004**: Map assets are bounded, wrapped, attributed and license-recorded. Rows: `US-EXPLAINER-VIDEO-R005`, `US-EXPLAINER-VIDEO-R006`.
- **FR-005**: Rendering and scene templates are deterministic, local and safe. Rows: `US-EXPLAINER-VIDEO-R007`, `US-EXPLAINER-VIDEO-R008`.
- **FR-006**: The scripts keep a safe posture. Rows: `US-EXPLAINER-VIDEO-R009`.
- **FR-007**: The production path runs offline end to end. Rows: `US-EXPLAINER-VIDEO-R010`.
- **FR-008**: The audit of a topic film refuses leaks, markup, failure text, weak contrast and colliding text. Rows: `US-EXPLAINER-VIDEO-R016`, `US-EXPLAINER-VIDEO-R034`, `US-EXPLAINER-VIDEO-R040`, `US-EXPLAINER-VIDEO-R048`.
- **FR-009**: A project is explained by one case in a drawn world whose events hang on words. Rows: `US-EXPLAINER-VIDEO-R055`.
- **FR-010**: A film is written from a checked brief in one of three formats. Rows: `US-EXPLAINER-VIDEO-R056`, `US-EXPLAINER-VIDEO-R061`, `US-EXPLAINER-VIDEO-R064`, `US-EXPLAINER-VIDEO-R066`, `US-EXPLAINER-VIDEO-R067`, `US-EXPLAINER-VIDEO-R068`.
- **FR-011**: The painted film passes measured gates before its master is rendered. Rows: `US-EXPLAINER-VIDEO-R057`, `US-EXPLAINER-VIDEO-R058`, `US-EXPLAINER-VIDEO-R060`, `US-EXPLAINER-VIDEO-R063`.
- **FR-012**: Strangers judge the finished film. Rows: `US-EXPLAINER-VIDEO-R059`.
- **FR-014**: A passed film is packed for its release, with a text version. Rows: `US-EXPLAINER-VIDEO-R065`.
- **FR-013**: The skill teaches the recipe with a whole example. Rows: `US-EXPLAINER-VIDEO-R062`.
- **FR-014**: Voice, bed and capture serve both kinds of film. Rows: `US-EXPLAINER-VIDEO-R014`, `US-EXPLAINER-VIDEO-R029`, `US-EXPLAINER-VIDEO-R036`, `US-EXPLAINER-VIDEO-R037`, `US-EXPLAINER-VIDEO-R047`.

## Success Criteria

- **SC-001**: The skill passes the catalog frontmatter, atomicity and budget gates. Rows: `US-EXPLAINER-VIDEO-R001`.
- **SC-002**: A beat table is a pure function of the script and the audio; reruns give equal bytes. Rows: `US-EXPLAINER-VIDEO-R002`, `US-EXPLAINER-VIDEO-R003`.
- **SC-003**: No fetched media reaches a render without a license record. Rows: `US-EXPLAINER-VIDEO-R005`, `US-EXPLAINER-VIDEO-R006`.
- **SC-004**: A frame is a pure function of time; the render replays identically. Rows: `US-EXPLAINER-VIDEO-R007`, `US-EXPLAINER-VIDEO-R008`.
- **SC-005**: The offline CLI run writes a beat table with no network and no voice engine. Rows: `US-EXPLAINER-VIDEO-R010`.
- **SC-006**: No passed film shows a host path, a home directory or a private name. Rows: `US-EXPLAINER-VIDEO-R016`, `US-EXPLAINER-VIDEO-R057`.
- **SC-007**: The retired sheets fail the gates for rest, drawn content and text; the example film passes them. Rows: `US-EXPLAINER-VIDEO-R057`, `US-EXPLAINER-VIDEO-R058`.
- **SC-008**: Three viewers who have seen nothing else retell the case and give no mark under 4. Rows: `US-EXPLAINER-VIDEO-R059`.
- **SC-009**: Every claim of a film has a quote in its source. Rows: `US-EXPLAINER-VIDEO-R056`.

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
