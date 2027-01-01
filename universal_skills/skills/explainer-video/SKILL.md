---
name: explainer-video
description: >-
  Makes short narrated animated films that explain a software project, a
  connector, a topic or a story on a map: brief, script, local voice, drawn
  scenes timed to the words, sound, gates and a rendered MP4. Use when the
  agent must turn a repository or a topic into a finished video that a
  stranger understands. Free and local; a paid voice enters only as a file.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '713802da612a5ea243f4530b0a563c9addc3a1301a6cf6cee080b4701a3888a9'
  author: Knuckles-Team
  domain: creative
  skill_type: skill
  tags: [video, animation, explainer, narration, maps, tts, rendering]
---
# Explainer Video

Make a film that a stranger enjoys and understands. Two kinds share the voice,
the timing and the sound:

- **A world film** explains a project or a connector through one small case in a
  drawn world. This is the default for software.
- **A topic film** explains a "what if" question (vector style) or a story on a
  map (map style).

Read [the film recipe](references/film-recipe.md) before a world film, and look at its
good and bad frames. `references/example/` holds two whole films that pass,
about a made-up product: copy one to begin.

## What makes a film good

1. **One everyday story with one question.** A person has a small trouble that
   everybody knows. The project enters late, as the help. A connector film is the
   exception: it shows what the connected service really does for the person who runs
   it. No stand-in from another world, no thing that only means something.
2. **Plain words.** Say what somebody does, in short sentences, without hurry.
3. **A person does the thing.** Somebody carries, hangs, reads, decides. Labels come
   after the event, never in place of it.
4. **One world, one camera.** The camera travels; nothing fades or cuts to a slide.
5. **The picture tells it alone.** Without sound, a stranger still knows the trouble,
   who did what, and how it ended.
6. **Nothing is claimed that no test shows.** Otherwise the film stays private.

## The order of work

1. Write the brief: viewer, problem, one case, facts with their quotes and tests, and
   the questions a stranger must be able to answer. Show it before you draw.
2. Write the script. Read it aloud. Every sentence has one visible event.
3. Make the storyboard (`film_series.py board`) and show it before you render. Look at
   each still **at full size**, again after every change: a contact sheet hides hands,
   faces and overlaps. Cover the caption: is the event still clear?
4. Run the gates. Repair the film, never a limit.
5. Render, and let three viewers answer who have seen nothing else. Repair what they
   misunderstood, once. Then show the film and the marks as they are to its owner.

## Formats

`flagship` (about two minutes, for somebody new), `connector` (60 to 75 seconds) and
`walkthrough` (chapters for a developer). Set `format` in `brief.json`.

## The scripts

Each prints its options with `--help` and exits non-zero with the reason.

- `film_brief.py` checks brief and script: facts in their sources, short sentences,
  terms after their picture, plain words, proof, counts, length, chapters.
- `narrate.py` speaks the script with a local voice, or times a supplied recording,
  and measures every word.
- `world_film.py` joins world, case and words: `stills`, `sound`, `cut`, `film`. `poses`
  paints every pose of the figures on one sheet.
- `film_gates.py` measures the painted film: rest, drawn content, sameness, text
  size, words, contrast. The master needs its pass for exactly these files.
- `cold_viewer.py` packs the film for fresh viewers and checks their answers.
- `film_series.py` is the short way. `board` voices a project and paints its storyboard;
  `build` runs every step after that, for a film of any format. `write` and `run` make
  connector films from small case files, and refuse one whose sources have not loaded.
  `fill` turns a list of short stories into those case files.
- `film_release.py` packs a passed film for its release: two sizes, captions, posters,
  the text version and a record with the digest of each file.
- `render_video.py` audits and renders a topic film; `page_audit.py` holds its rules.
- `stitch_tiles.py` and `fetch_archival.py` get maps and free photographs with a
  license record. `mix_audio.py` mixes a voice with a soft bed.

## Topic films

Copy `explainer_scene.html` or `map_scene.html` from `references/templates/` to
`project/scene.html` and fill `manifest.json` as the
[production notes](references/production.md) describe. Stitch maps and fetch photographs
first when the style is a map. Then, in place of the world film steps:

```bash
python scripts/render_video.py --html project/scene.html --audit 4,10,17 --out project/audit.jpg
python scripts/mix_audio.py --vo project/assets/narration.wav --beats project/assets/beats.json --out project/assets/mix.wav
python scripts/render_video.py --html project/scene.html --audio project/assets/mix.wav --duration 34 --out project/final.mp4
```

## Rules for every film

- Made-up people and data only. No hosts, private addresses, accounts or paths.
- No logo of another company, and no music or picture without a recorded free license.
- A paid voice enters only as an audio file. The skill reads and stores no key.
- Names keep their spelling on screen; the voice has its own pronunciation table.
- FFmpeg and a Chromium browser must be on the host. The skill installs nothing.

<!-- spec:begin -->
## Goal

Make a narrated, drawn film that a stranger enjoys, understands and can retell.

## Steps

1. Write a brief and a script that hold against their sources.
   - Run: `python scripts/film_brief.py --project project --root demo=../demo`
   - Verify: It reports 0 findings; every fact was found in the file it names.
2. Speak the script and measure every word.
   - Run: `python scripts/narrate.py --script project/script.json --out-dir project/assets`
   - Verify: `project/assets/beats.json` confirms start and end times for every word.
3. Paint stills at the important words and look at each one.
   - Run: `python scripts/world_film.py stills --project project --out project/stills --sheet project/sheet.png --still ask:why door:may+0.9`
   - Verify: Check that each still shows its event without its caption.
4. Measure the painted film with the gates.
   - Run: `python scripts/film_gates.py --project project`
   - Verify: `project/gates.json` confirms `passed` is true.
5. Mix the sound and render the master from the film that passed.
   - Run: `python scripts/world_film.py film --project project --out project/film.mp4`
   - Verify: FFprobe confirms 1920x1080, 30 fps, and sound as long as the picture.
6. Pack the film for three viewers who have seen nothing else.
   - Run: `python scripts/cold_viewer.py pack --project project --film project/film.mp4 --out project/viewers`
   - Verify: Confirm that mute, words and look exist and that no expected answer is in them.
7. Check what the viewers understood.
   - Run: `python scripts/cold_viewer.py check --project project --pack project/viewers`
   - Verify: It reports 0 findings: all answers fit and every mark is 4 or 5.
8. Pack the film for its release.
   - Run: `python scripts/film_release.py --project project --film project/film.mp4 --out project/release --tag film-1.0.0`
   - Verify: `project/release/player.json` confirms a digest for each of the seven files.

## Outputs

- A 1080p MP4 whose events land on the spoken words, with chapter marks for a walkthrough.
- A passed gates.json for exactly this film and the answers of the cold viewers.
- The release files of the film, with a text version for people who cannot watch.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: It reports 0 findings; every fact was found in the file it names | Correct the sentence or the fact that the finding names; never drop the quote. |
| Step 2 fails | The check did not hold: `project/assets/beats.json` confirms start and end times for every word | Install the voice that the hint names, or pass `--narration <file>`, and rerun. |
| Step 3 fails | The check did not hold: Check that each still shows its event without its caption | Correct the case, the cue or the scene that the message names, and paint again. |
| Step 4 fails | The check did not hold: `project/gates.json` confirms `passed` is true | Go to the named time and give the picture an event, larger text or less text; then rerun. |
| Step 5 fails | The check did not hold: FFprobe confirms 1920x1080, 30 fps, and sound as long as the picture | Run the gates again when the film changed after them; otherwise fix what the message names. |
| Step 6 fails | The check did not hold: Confirm that mute, words and look exist and that no expected answer is in them | Render the film again when it is older than its gates, and pack again. |
| Step 7 fails | The check did not hold: It reports 0 findings: all answers fit and every mark is 4 or 5 | Repair the sentence or picture that was not understood, then start again at its step. |
| Step 8 fails | The check did not hold: `project/release/player.json` confirms a digest for each of the seven files | Complete `text.json` when it names a scene or a sentence; otherwise fix what the message names. |
<!-- spec:end -->
