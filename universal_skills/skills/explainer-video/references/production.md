# Production notes — explainer-video

This reference covers what the compiled steps do not: the beat structure,
the manifest shape each scene template expects, the licensing rules for
fetched media, and the deterministic-render contract.

## Beat structure

A short explainer runs on a small beat skeleton, edited into real narration:

1. **hook** — the question or claim, in one breath.
2. **framing** — what the video will do, in one sentence.
3. **scale** — how big, fast or old the thing is.
4. **personal** — one concrete, touchable example.
5. **twist** — the part the viewer did not expect.
6. **stat** — one number that carries the whole story.
7. **callback** — the answer, restated plainly.

Rules that keep a short explainer readable:

- One idea per sentence; sentences stay under about 20 words.
- Every narration word lands on a visual change: a camera move, a
  transformation, a caption pill, or a cut. If a beat has no visual event,
  merge it into its neighbour.
- Cuts land on sentence boundaries measured from the audio (`beats.json`),
  never on a rounded guess.
- The title card leaves within the first third; captions stay under two
  lines so the visual keeps the centre of the frame.

## Filling `manifest.json`

Both scene templates load one `manifest.json` from the project root and
expose `window.renderAtTime(t)` plus `window.__ASSETS_READY`.

From `script.json` (the narration script) and `beats.json` (the measured
beat table) build the manifest:

```json
{
  "title": "What if the Sun vanished?",
  "duration": 34.0,
  "beats": [ ... the sentences array from beats.json, verbatim ... ],
  "palette": {"bg1": "#0b1026", "bg2": "#1b2a6b", "accent": "#ffd166",
              "subject": "#ff9f43", "text": "#f5f7ff"}
}
```

For the map style, add the map and photo layers, each with its attribution
copied from `maps_meta.json` and `ledger.json`:

```json
{
  "maps": [
    {"file": "harbor.png", "attribution": "...",
     "cuts": [{"t0": 0, "t1": 8, "from": [0.5, 0.5, 1.0],
                "to": [0.42, 0.46, 1.25]}]}
  ],
  "photos": [
    {"file": "01-old-harbor.jpg", "caption": "The harbor, 1962",
     "attribution": "Photo by ... (public domain)", "t0": 8, "t1": 12}
  ]
}
```

Camera values are `[centerX, centerY, zoom]` as fractions of the map
image; `zoom 1` shows the full stitched frame. Keep every move inside the
wide-bleed margin (`bleed_px` in `maps_meta.json`) so a stitched edge is
never visible.

## Licensing and attribution

- Fetched archival media is filtered to free licenses only (public domain,
  CC0, CC BY, CC BY-SA) at fetch time; anything else is refused and the
  ledger records nothing for it.
- Every fetched photo and every stitched map is recorded in `ledger.json`
  with its source page, license, license URL and artist (photos) or
  provider attribution note (maps).
- The attribution string travels into the scene manifest and stays visible
  on screen for the life of the asset, per the provider's terms.
- Redistributing the finished video is the producer's responsibility: check
  the recorded licenses cover the intended use before publishing anywhere.
- Tile providers keep their own terms and rate limits; the stitcher sends
  an honest user agent naming this skill and keeps tile volume small.

## Deterministic render contract

- A frame is a pure function of time: `renderAtTime(t)` with the same `t`
  and the same assets paints the same pixels. No `Date.now`, no unseeded
  randomness, no timers, no remote fetches inside a template.
- The renderer seeks frames in time order and pipes them to the encoder,
  so the master MP4 replays identically.
- Run the `--audit` contact sheet before every full render: it exposes cut
  seams, clipped captions and pin drift while they are still cheap to fix.
- Never render over a bad audit sheet; fix the beat times or the scene
  layout and audit again.

## Voice engines, free and local by default

- **provided**: a narration file from any service, passed with
  `--narration`. A paid cloud voice stays outside this skill: no key is
  read, stored or embedded anywhere.
- **local**: an importable local neural engine, when the running Python
  can import it; give it `--engine-model` and `--engine-voices` file paths.
- **espeak**: the system voice command, free and local, no Python package.

The engine choice never changes the beat table contract: sentence times
come from the audio, word times split each sentence by syllable weight.
