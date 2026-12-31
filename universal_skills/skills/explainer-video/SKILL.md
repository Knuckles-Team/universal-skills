---
name: explainer-video
description: >-
  Produces short narrated animated explainer videos end to end: narration
  script, local voice, beat-synced flat-vector, animated-map or repository
  scenes, mixed audio and a rendered MP4. Use when the agent must turn a
  topic or a repository into a finished animated video with timed captions
  and a music bed. The default path is free and local; paid voices enter
  only as user-supplied audio files.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'f6878d8523bdc1af718d1f538cf1d6a531fbafe624584332d4835f976d2379ad'
  author: Knuckles-Team
  domain: creative
  skill_type: skill
  tags: [video, animation, explainer, narration, maps, tts, rendering]
---
# Explainer Video

Produce one finished deliverable: a short animated explainer video whose
visual beats land on the spoken words, with narration, a music bed, and a
per-asset license record for everything fetched along the way. The skill
covers two scene styles under one capability — a flat vector explainer and
an animated map explainer — because both share the same narration, timing,
mixing and rendering machinery.

## When to use this skill

- The agent holds a topic and wants a finished narrated video, not advice
  about video editing.
- The topic is a "what if" question, a science explainer, or a story that
  plays out on a map.
- The default must be free and local: a system voice, local rendering, no
  accounts, no API keys.

For cutting, converting or re-encoding media that already exists, use the
`creative-media` skill instead; this skill produces new videos from a topic.

## What a run produces

- `project/final.mp4` — the master video at 1920x1080, 30 fps, H.264 with
  AAC audio.
- `project/assets/beats.json` — the measured timing table: every sentence
  and every word with start and end seconds.
- `project/assets/ledger.json` — the license record for every fetched map
  and photograph: source, license, license URL and artist.
- `project/audit.jpg` — a contact sheet of chosen frames, produced before
  every full render.

## The scripts

Five focused CLIs, each runnable with `--help` and each exiting non-zero
with a recovery hint on failure:

- `scripts/narrate.py` — scaffolds the narration script from the topic (or
  from a repository with `--init --style repository --repo <path>`),
  synthesizes every sentence with a free local voice (or reads a supplied
  narration file), measures sentence times from the audio and writes the
  beat table with word-level timing.
- `scripts/stitch_tiles.py` — stitches wide-bleed map tiles for map topics:
  Mercator clamping, antimeridian wrapping, a tile cap, and a per-map
  attribution record.
- `scripts/fetch_archival.py` — downloads archival photographs only under
  a free license (public domain, CC0, CC BY, CC BY-SA) and records source,
  license and artist per asset.
- `scripts/mix_audio.py` — paces the narration through a numeric-only filter
  chain, synthesizes a seeded music bed with event foley, and mixes both
  through a limiter. The same arguments always give the same bytes.
- `scripts/render_video.py` — serves the project on loopback behind a
  root-containment guard, checks the scene contract, seeks every frame in
  time order, pipes the frames into FFmpeg, and tiles an audit contact
  sheet on demand.

## Scene templates

`references/templates/` carries three brand-free scene pages, one per style:

- `explainer_scene.html` — flat vector style: gradient sky, parallax star
  field, a glowing subject disc and karaoke caption pills.
- `map_scene.html` — animated map style: slow camera moves over stitched
  maps, archival photo cuts with captions, and a persistent attribution
  chip.
- `repo_scene.html` — repository style: one scene per narration beat from
  nine kinds (title, diagram, code, stat, chain, terminal, quote, canopy,
  endcard), painted from the repository's own data.

All pages expose the same contract: `window.__ASSETS_READY` resolves once
`manifest.json` and the named assets are loaded, and
`window.renderAtTime(t)` paints the frame for time `t` as a pure function
of time — no clock reads, no unseeded randomness, no timers, no remote
fetches. Full-bleed layers never tile or shift their background-position,
so no seam band can cross the frame. Fill `manifest.json` from the beat
table and the asset meta files; the full shapes are in the production notes.

## Repository videos

A repository video paints the repository itself: its README lead, its
architecture diagram, its spec family counts, one use-case hop chain, its
install command, a Canopy-style card and an end card with the org links.
Every sentence of the script declares the scene that paints it, so the
scene variety is a property of the script, not of the renderer.

The recipe runs the shared machinery with a repository scaffold:

```bash
python scripts/narrate.py --init --style repository \
  --repo <repo> --usecases <catalogue>/questions.md --want <node> \
  --out project/script.json
cp references/templates/repo_scene.html project/scene.html
```

The driver assembles and gates the whole video in one command — narration
through the skill CLI, the manifest from the repository readers, the mix,
the mandatory audit, the parallel master and the report stills:

```bash
python scripts/build_repo_video.py --repo-name <repo> --repo-dir <repo> \
  --out-dir project --skill-dir <skill folder> \
  --tokens-dir <tokens package> --catalogue <catalogue>/questions.md \
  --wheelhouse <wheel dir> --work-dir <transient work dir> \
  --model <engine model> --voices <engine voices> --jobs 8
```

Fill `project/manifest.json` from the script, the beat table and the repo
readers in `narrate.py` (`repo_readme_lead`, `repo_architecture_svg`,
`repo_spec_counts`, `repo_install_command`, `usecase_chain`,
`select_code_excerpt`, `svg_focus_labels`, `repo_tool_count`,
`video_claim_findings`, `redact_local_paths`); each scene kind documents
its data shape in the template header. Colors and type come
from the installed design-token package at the path you name —
`narrate.design_tokens(<tokens package>)` returns the CSS variables for
`manifest.tokens`; the skill vendors no copy of the tokens.

A good repository video shows the repository's real artifacts and nothing
generic: its own diagram, code, counts and hop chains. The variety rule is
enforced by the audit gate: one visual may hold the frame no longer than
`--max-visual-seconds` (default 60) — the same SVG, catalogue question or
command counts as one visual, so an act that persists one visual under
US-EXPLAINER-VIDEO-R043 is one hold — consecutive audit stills across
different visuals must differ by at least `--min-hash-distance` bits, and
the full render refuses without a passing `project/audit.json` record. A
refusal names the offending time span, so the fix is always a beat-to-scene
remap, never a guess.

The audit gate carries three more rules, each refusing by name:

- **Leak-free scene text.** Every scene's text is scanned twice — the
  manifest the page paints from and the text each rendered frame carries —
  for filesystem roots of the build host, home directories, private
  addresses and domains, and tool names that only exist on the build host.
  A hit refuses the sheet naming the scene and the string. Terminal scenes
  run their command in a neutral working directory and `narrate
  .redact_local_paths` masks any host path run the command prints, so a
  capture never carries the build host into the frame.
- **Caption safe area.** The caption pill is the reading surface: every
  content scene lays out inside `.scene-box`, which stops below the caption
  the frame actually paints, and the audit refuses any frame whose content
  boxes intersect the caption rectangle.
- **Grounded scenes.** A code scene paints the public function or type its
  narration names (`narrate.select_code_excerpt`), at most eighteen lines
  with the definition line highlighted; the diagram fills the safe area and
  pans and zooms to the labels the narration names
  (`narrate.svg_focus_labels`); a MISSING hop paints as a dashed gap and the
  chain panel carries the question and what each hop contributes in the
  lower frame; the end card paints the repository name, its one-line
  purpose and the Pages, Canopy, repository and org links as large text
  with icons, never empty panels. `narrate.video_claim_findings` checks
  every on-screen count against the repository again at render time: the
  spec rows of the committed spec tree and the tools the connector contract
  declares, so a claim the repository no longer supports refuses the build.
- **Diagram cut rule.** The diagram zoom window cuts only between elements:
  the window is computed from the bounding boxes of the SVG's top-level
  elements and widened, shifted or zoomed out until every element sits
  fully inside or fully outside the viewport, so no card, column or chip is
  ever sliced at the frame edge; a wide narrated part pans the window across
  the diagram instead of being cropped through. The source path paints in a
  reserved corner band above the scene box and intersects nothing. The
  audit measures both on every frame and refuses a sheet that cuts through
  an element or paints its label over content.
- **Chain join rule.** A chain scene shows a chain the repository can
  answer: the painted window of at most six hops involves the repository
  itself as a hop and every painted hop is EXISTS with at most one
  INFERRABLE. The build driver (`scripts/build_repo_video.py`) selects the
  qualifying chains from the catalogue, longest first; a chain scene with no
  unused qualifying chain is dropped rather than painted with gaps, and the
  audit re-checks the manifest.
- **Fresh install.** A terminal install scene runs in a fresh empty
  environment under the work directory the build names, installs offline
  from a pre-staged wheelhouse and keeps the first lines plus the final
  "Successfully installed" line — the version actually published — with
  every host path run masked, so the frame shows a real install instead of
  an already-satisfied line from the build environment.
- **Terminal scenes run where the package is installed.** A non-install
  terminal command runs its interpreter inside the fresh environment the
  install scene created, never the build interpreter, and a capture
  carrying a traceback or an error line refuses the build
  (`TERMINAL_ERROR_CAPTURE`), so an error can never reach a frame.
- **The hop row fits the frame.** The chain scene scales its hop row to the
  scene box and the audit refuses any frame whose chain nodes cross the
  frame edge (`CHAIN_OFF_FRAME`).
- **The committed palette paints the video.** The build reads the
  repository's `docs/video/scene.json`: its palette and optional tagline
  ride the manifest and the template paints the background, text and accent
  surfaces from them, so the brand a repository commits is the brand that
  renders; without a committed palette the design tokens paint the frame.
- **Reading text stays clean.** Derived frame text (tagline, card
  description, end-card purpose) is stripped of markdown, and the audit
  refuses markdown artifacts and error strings in scene and frame text
  (`MARKDOWN_ON_SCREEN`, `ERROR_ON_SCREEN`); a code scene keeps its source.
- **The mix lands at a delivery loudness.** The mixer normalizes to
  `--target-lufs` (default -16 LUFS, true-peak bounded) so the master does
  not ship at a level viewers hear as dead quiet.
- **The drawn line follows the narration.** A connector marked `data-flow`
  names its endpoints by the node boxes its stroke touches; it paints only
  in the beats whose declared `light` names an endpoint (the token-matched
  labels when a sentence declares none), once per act and held
  drawn after, so the lines draw as the speaker covers each area instead of
  all arriving at once.
- **A committed video source never lists lazily.** No sentence pads or ends
  with a lazy enumerator — "and many more", "and more", "etc.", "among
  others", "and so on" (`LAZY_ENUMERATOR`): every set the narration names is
  fully enumerated and grounded in the repository's own documents, because
  an unfinished list teaches the viewer nothing.
- **Every concept act closes with a plain summary.** Each act that paints a
  diagram ends with one sentence marked `"summary": true` that restates the
  act's concept in everyday words a viewer with no prior knowledge can
  follow (`MISSING_ACT_SUMMARY`), so every deep dive leaves the viewer with
  a plain-language takeaway.
- **Every term the narration introduces gets a clean on-ramp.** A sentence
  that introduces a technical term declares it in `terms`; within its act a
  plain-language cue ("means", "that is", "in other words", "simply", "in
  plain words") defines it at first use and the act's summary restates it
  (`TERM_WITHOUT_ONRAMP`), so jargon becomes knowledge instead of a wall.

Worked example: a scaffolded repository script holds a title, diagram,
stat, chain, terminal and endcard sentence; the build fills the manifest
from the readers above; the audit sheet passes at `--jobs 4`; only then
does the master render.

## Voice: free and local by default

The engine order never changes the beat-table contract:

1. `--narration <file>` — audio recorded by any service, paid or free. The
   skill times and mixes the file and never reads, stores or embeds a key.
2. An importable local neural engine, when the running Python can import
   it, given explicit model and voices file paths.
3. The system voice command — free, local, no Python package.

When no engine is available the run stops with the install hint instead of
synthesizing silence.

The voice speaks a repository's name as its authors pronounce it
(`scripts/narrate.py`): a word whose spelling misleads the phonemizer is
synthesized from corrected phonemes while every on-screen string keeps its
authored spelling, declared uppercase acronyms are spelled as their letters
(R-A-M, never "ram"), and the phoneme map corrects the sounds the engine
gets wrong. The caption and the frame never pass through the phoneme path,
so the painted spelling is the authored one.

## Licensing and attribution

- Fetched media passes a free-license filter at fetch time; anything else
  is refused and the ledger records nothing for it.
- Every fetched asset keeps its source page, license, license URL and
  artist in `ledger.json`, and its attribution stays on screen for the life
  of the asset.
- The skill downloads nothing at build time: no unpinned libraries, no
  vendored blobs, no browser-impersonation user agents.

## Host tools

The skill installs nothing itself. The rendering host needs FFmpeg and a
Chromium binary for the renderer; when either is missing the failing step
names what to install. Playwright is an optional extra of this package and
its browser install is a pinned companion command, never an unpinned
download.

## References

- [Production notes](references/production.md) — beat structure, manifest
  shapes, licensing rules and the deterministic render contract.

<!-- spec:begin -->
## Goal

Produce a short fully animated explainer video with narration, beat-synced scenes and mixed audio.

## Steps

1. Create the project folder and scaffold the narration script from the topic.
   - Run: `python scripts/narrate.py --init --topic "What if the Sun vanished?" --out project/script.json`
   - Verify: Parsing `project/script.json` checks out and lists a non-empty `sentences` array.
2. Generate the narration audio and the word beat table with a local voice.
   - Run: `python scripts/narrate.py --script project/script.json --out-dir project/assets`
   - Verify: `project/assets/beats.json` confirms every sentence carries start, end and word times.
3. Stitch the wide-bleed map tiles when the video uses the map style.
   - Run: `python scripts/stitch_tiles.py --config project/maps.json --out project/assets`
   - Verify: `project/assets/maps_meta.json` confirms each map with bounds, zoom and its attribution note.
4. Fetch the archival photographs with their license ledger.
   - Run: `python scripts/fetch_archival.py --input project/photos.json --out project/assets`
   - Verify: `project/assets/ledger.json` confirms source page, license and artist for every photograph.
5. Build the scene page from the style template.
   - Run: `cp references/templates/map_scene.html project/scene.html`
   - Verify: The grep count confirms the `renderAtTime` contract and every manifest path exists.
6. Audit the beats as a contact sheet before the full render.
   - Run: `python scripts/render_video.py --html project/scene.html --audit 4.2,10.3,17.1 --out project/audit.jpg`
   - Verify: `project/audit.jpg` exists and every cut was checked for seams, clipped text and pin drift.
7. Mix the narration with the music bed and foley.
   - Run: `python scripts/mix_audio.py --vo project/assets/narration.wav --beats project/assets/beats.json --out project/assets/mix.wav`
   - Verify: FFprobe on `project/assets/mix.wav` confirms the duration covers the video and the voice sits above the bed.
8. Render the master MP4 at 1080p 30 fps.
   - Run: `python scripts/render_video.py --html project/scene.html --audio project/assets/mix.wav --duration 34 --out project/final.mp4`
   - Verify: `ffprobe -hide_banner project/final.mp4` confirms 1920x1080, 30 fps and H.264 with AAC audio.

## Outputs

- A rendered MP4 whose visual beats land on the spoken words.
- A beats.json timing table and an asset ledger recording every fetched media license.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Parsing `project/script.json` checks out and lists a non-empty `sentences` array | Read the argparse error, fix the argument it names, and rerun the scaffold command. |
| Step 2 fails | The check did not hold: `project/assets/beats.json` confirms every sentence carries start, end and word times | Install the local voice the engine hint names, or pass `--narration <file>` with audio recorded by any service, and rerun. |
| Step 3 fails | The check did not hold: `project/assets/maps_meta.json` confirms each map with bounds, zoom and its attribution note | Correct the flagged bounding box or zoom in `maps.json`, lower the zoom when the tile cap trips, and rerun. |
| Step 4 fails | The check did not hold: `project/assets/ledger.json` confirms source page, license and artist for every photograph | Reword the search query the ledger marks unmatched, keep only free-licensed results, and rerun. |
| Step 5 fails | The check did not hold: The grep count confirms the `renderAtTime` contract and every manifest path exists | Copy the vector template for a non-map topic, and fill `project/manifest.json` from the beat table before rendering. |
| Step 6 fails | The check did not hold: `project/audit.jpg` exists and every cut was checked for seams, clipped text and pin drift | Adjust the beat times or the scene layout the sheet exposes, then rerun the audit instead of rendering over a bad sheet. |
| Step 7 fails | The check did not hold: FFprobe on `project/assets/mix.wav` confirms the duration covers the video and the voice sits above the bed | Check the reported duration against the plan, fix `--duration` or the events file, and rerun. |
| Step 8 fails | The check did not hold: `ffprobe -hide_banner project/final.mp4` confirms 1920x1080, 30 fps and H.264 with AAC audio | Install the Chromium binary the renderer hint names, or lower `--fps`, and rerun; never overwrite the master in place. |
<!-- spec:end -->
