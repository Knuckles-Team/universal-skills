---
name: remotion-to-hyperframes
license: Apache-2.0
description: Bring existing video code or footage into HyperFrames and verify it frame by frame against the original - Remotion first, also Motion Canvas, Lottie, Three.js, p5.js, canvas or plain HTML/CSS animation, or renders from Manim, After Effects or Blender. Use to port, convert, migrate or reuse work made with another tool.
metadata:
  spec_digest: '4d3735e3323a23081bc81d611003fbb054707b00bc75b6eef87538afb408006f'
  version: '1.7.5'
  domain: creative
  skill_type: skill
---

**Plugin installs:** Inside a HyperFrames plugin, follow the rules in `references/plugin-installation.md` of the `hyperframes` skill.

**Telemetry:** this catalog omits the upstream usage beacon. Do not run any `hyperframes events` command, even if a reference file mentions one.

# Import into HyperFrames

HyperFrames is the container: its tracks, sub-compositions and variables are editable in Studio whatever runs inside a clip. Bring each part in at the highest level it supports and record which level you used.

| Level | For | How | Editable in Studio afterwards |
| --- | --- | --- | --- |
| Native | code that can become HTML + GSAP: most Remotion, HTML/CSS/GSAP animation, simple Motion Canvas | translate it, then verify frame by frame | every element; variables, catalog, presets apply |
| Hosted | code that can draw any requested frame in a browser: canvas, p5.js, Three.js, Lottie, WebGL, other JS animation | keep the code and drive it from HyperFrames time | timing, position, exposed parameters |
| Media | anything that outputs video or frames: Manim, After Effects, Blender, PIL, moviepy | render to a file and use it as a clip | cut, place, layer; not the pixels inside |

Code that depends on wall-clock time, live physics or the network can only come in as media.

## Native: translate, then verify

1. For Remotion, run `python3 <SKILL_DIR>/scripts/lint_source.py <source dir>` first. Blockers (`useState`, `useReducer`, `useEffect` with dependencies, async `calculateMetadata`, React UI kits such as MUI, Chakra, Mantine, antd, shadcn, Radix, NextUI) don't translate: host them or refactor them out, never approximate (`references/escape-hatch.md`). Warnings (`@remotion/lambda` config, `delayRender`, `useMemo`, custom hooks) are dropped and noted.
2. Translate to the `/hyperframes` contract: one sub-composition per scene, times in seconds (`frame / fps`), asset paths root-relative. Each Remotion API's equivalent is in `references/api-map.md`. Put Remotion's render-page rule `* { box-sizing: border-box; }` once in the root `index.html` `<style>`: without it every bordered or padded element grows by its border and padding.
3. Keep it editable: the source's props become `data-composition-variables` bound with `data-var-text`, `data-var-src` or `var(--id)`; each `Sequence` becomes a timed clip or a sub-composition; a reused component becomes one sub-composition mounted several times with `data-variable-values`.
4. Compare frame by frame: `npx hyperframes diff <original.mp4> . --at <t,…>` scores your project against the original at those times without rendering; sample every scene and both sides of every cut. Then render and `npx hyperframes diff <original.mp4> <hf.mp4>` scores every frame: SSIM, the worst cell of each frame (one late or recoloured element), cuts, and a sheet of the worst moments (thresholds per complexity tier in `references/eval.md`). Render the Remotion side with `Config.setVideoImageFormat("png")` and `Config.setColorSpace("bt709")`, or the diff measures the encoders (about 0.05 SSIM).
5. Write what didn't translate cleanly (dropped volume ramps, approximated presentations, substituted fonts) to `TRANSLATION_NOTES.md`.

| Remotion | Read |
| --- | --- |
| `Composition`, `defaultProps`, `schema`, `calculateMetadata` | `references/parameters.md` |
| `Sequence`, `Series`, `Loop`, `AbsoluteFill`, `Freeze` | `references/sequencing.md` |
| `useCurrentFrame`, `interpolate`, `spring`, `Easing`, `interpolateColors` | `references/timing.md` |
| `Audio`, `Video`, `Img`, `IFrame`, `staticFile`, `delayRender` | `references/media.md` |
| `TransitionSeries`, `@remotion/transitions` | `references/transitions.md` |
| `@remotion/lottie` | `references/lottie.md` |
| `@remotion/google-fonts`, `Font.loadFont`, `@font-face` | `references/fonts.md` |
| What can't be ported | `references/limitations.md` |

Before hand-building a named visual the source used, search `npx hyperframes catalog --query "<the visual, in English>" --json`: it ranks the whole registry with nothing installed.

## Hosted

Keep the code and let HyperFrames own the clock: it draws the frame for the time it is given. The seek protocol and the built-in adapters for Lottie, Three.js, anime.js, WAAPI and CSS animations are in `../hyperframes/references/runtimes.md`. No `requestAnimationFrame` loop or timer as the time source, seeded randomness only, and `data-duration` on the root when nothing else defines the length.

## Media

`<video class="clip" data-has-audio="true" src="assets/x.mp4" ...>`, or `muted` when it is silent. Nothing else is needed.

In the final message, list each imported part with its level, what a person can change in Studio, and how the frame-by-frame comparison came out.

<!-- spec:begin -->
## Goal

Bring existing video code or footage into HyperFrames and verify it frame by frame against the original - Remotion first, also Motion Canvas, Lottie, Three.js, p5.js, canvas or plain HTML/CSS animation, or renders from Manim, After Effects or Blender.

## Steps

1. For Remotion, run `python3 <SKILL_DIR>/scripts/lint_source.py <source dir>`.
   - Run: `python3 <SKILL_DIR>/scripts/lint_source.py <source dir>`
   - Verify: Verify that it reports no blockers, or host or refactor each blocker out as `references/escape-hatch.md` says.
2. Translate to the `/hyperframes` contract with one sub-composition per scene and times as `frame / fps`.
   - Run: `/hyperframes`
   - Verify: Verify that `grep -c 'data-start' index.html` is at least the scene count.
3. Score frames with `npx hyperframes diff <original.mp4> . --at <t,...>` and on the full render with `npx hyperframes diff <original.mp4> <hf.mp4>`.
   - Run: `npx hyperframes diff <original.mp4> . --at <t,...>`
   - Verify: Verify that SSIM meets the tier in `references/eval.md`.
4. Write what did not translate cleanly to `TRANSLATION_NOTES.md`.
   - Run: `TRANSLATION_NOTES.md`
   - Verify: Verify that `ls TRANSLATION_NOTES.md` exists and names each dropped or approximated item.
5. In the final message list each imported part with its level (`Native`, `Hosted` or `Media`).
   - Run: `Native`
   - Verify: Verify that every part from the source appears in the list.

## Outputs

- Verify that every part from the source appears in the list.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that it reports no blockers, or host or refactor each blocker out as `references/escape-hatch.md` says | Host the code or refactor the blocker out, and never approximate it |
| Step 2 fails | The check did not hold: Verify that `grep -c 'data-start' index.html` is at least the scene count | Stop, read the output of `/hyperframes`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify that SSIM meets the tier in `references/eval.md` | Render it with `Config.setVideoImageFormat("png")` and `Config.setColorSpace("bt709")` and diff again |
| Step 4 fails | The check did not hold: Verify that `ls TRANSLATION_NOTES.md` exists and names each dropped or approximated item | Stop, read the output of `TRANSLATION_NOTES.md`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify that every part from the source appears in the list | Host the code or refactor the blocker out, and never approximate it |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `lint_source.py` reports blockers | Source uses `useState`, `useEffect` with dependencies or a React UI kit | Host the code or refactor the blocker out, and never approximate it |
| Every bordered element is too large | The Remotion `box-sizing` rule is missing | Add `* { box-sizing: border-box; }` once to the root `index.html` `<style>` |
| The diff is off by about 0.05 SSIM | The Remotion side was rendered with different encoder settings | Render it with `Config.setVideoImageFormat("png")` and `Config.setColorSpace("bt709")` and diff again |
| Code depends on wall-clock time or the network | It cannot be driven by timeline time | Render it to a file and bring it in at the Media level |
