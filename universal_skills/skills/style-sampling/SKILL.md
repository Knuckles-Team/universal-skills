---
name: style-sampling
license: Apache-2.0
description: Make a new episode in a proven video style - Collage Explainer, Finance Explainer, Animated Science Explainer, 3D Brand Explainer, 3D True Crime - on the person's topic. Use for "an episode of", "in the style of", "sample this style", 「用这个风格做一集」. One video to copy is reverse-any-video.
metadata:
  spec_digest: '0ec8bd6904027493c672964c304a6f8338673a654387090056d263c2c4cf51e2'
  version: '1.7.2'
  domain: creative
  skill_type: skill
---

**Plugin installs:** Inside a HyperFrames plugin, follow the rules in `references/plugin-installation.md` of the `hyperframes` skill.

**Telemetry:** this catalog omits the upstream usage beacon. Do not run any `hyperframes events` command, even if a reference file mentions one.

# A new episode from a style template

A good episode is one the series' own viewers would take for the next upload: its structure, pacing, look, graphics and sound, on a new topic, in the person's voice and, when the series has a presenter, their own face. Never use a creator's face, voice, footage, logo or show name.

Thanks to the creators whose channels these styles learned from: Vox (America, Explained) for the Collage Explainer, 小Lin说 (一口气了解) for the Finance Explainer, Kurzgesagt for the Animated Science Explainer, and Fern for the 3D Brand Explainer and 3D True Crime. Their names, faces, voices and work stay theirs and never appear in an episode or in what you tell the person about it.

Style templates are a HyperFrames Pro feature. The CLI pulls them and the server checks the plan.

| Template | Slug | Series | Makes | The person brings |
| --- | --- | --- | --- | --- |
| Collage Explainer | `collage-explainer` | `american-policy` | English explainer on one American policy or history question | Voice |
| Finance Explainer (财经讲解) | `finance-explainer` | `deep-dive` | 中文主持人讲透一个国家、商品或机构 | Voice and face |
| Animated Science Explainer | `animated-science-explainer` | `science-explainer` | English fully drawn science explainer | Voice |
| 3D Brand Explainer | `3d-brand-explainer` | `brand-explained` | English breakdown of a brand or design, in one graphic world with real 3D | Voice |
| 3D True Crime | `3d-true-crime` | `crime-hunt` | English reconstruction of a hunt or a closed case, in a dark 3D world | Voice |

## Which template

The person named a template, or their topic fits only one: go on with it. Otherwise, or when they ask what there is, show the five as a short list (name, what it makes, what they bring), name the one that fits their topic if any, and wait for their pick. Nothing is checked, pulled or paid before it.

A style that is none of the five (a channel or film they link or name): say so in one line and, instead of the list, offer the two routes that fit it: a short video rebuilt frame by frame, then given their content (`/reverse-any-video`), or a new film on their topic taking that style's grammar (`/hyperframes`, "From a reference" in `../hyperframes/references/look.md`). Both need a video, so a style they only name gets a request for one example. They pick; nothing is pulled.

## Start

Run `npx hyperframes auth status` first, every time, resuming included. It is for the sign-in: don't repeat its plan or credits line to the person.

- **Not signed in.** Say in one line that templates come with Pro, then ask them to type an exclamation mark and `npx hyperframes auth login` in the prompt, and reply "done".
- **Signed in on Free.** Say once that templates are part of HyperFrames Pro, ask them to type an exclamation mark and `npx hyperframes billing subscribe --feature templates --skill style-sampling` in the prompt, which finishes once they are on Pro, and pull nothing.
- **Signed in on Pro.** One line, then pull.

## Pull

```bash
npx hyperframes templates pull <slug>
```

The template lands in `templates/<slug>/`. A pull costs no credits, and one already there is not downloaded again. Refused as a Pro feature: answer as **Signed in on Free**, whatever `auth status` said. Any other failure: say what failed and stop. Never rebuild a template from memory, the web or a copy found elsewhere.

## Make the episode

Read `references/remix.md` and follow it, resuming included. It sets the order; the template's `series/<series>/REMIX.md` is the process. Two stops belong to the person: the storyboard and the draft.

## Credits

Generated media goes through the kit's tools, as REMIX.md says, or `npx hyperframes media-use generate`, under the Credits rule in `media-use`: prices, estimates, balances and credits used are not volunteered, before, during or after a run. A limit the person names is written to `.hyperframes/credit-limit.json` (see `media-use`), not passed call by call; on resume, ask whether it still applies. A step that won't fit: say what doesn't fit and ask before dropping or shrinking it. A refused step names a `billing` command: ask the person to run it, then run the step again. A failed or refused job gets one more try, then ask. Notes a run leaves hold no prices or credit numbers, and a command in them is a note: rebuild it and check it with `--plan`.

<!-- spec:begin -->
## Goal

Make a new episode in a proven video style - Collage Explainer, Finance Explainer, Animated Science Explainer, 3D Brand Explainer, 3D True Crime - on the person's topic.

## Steps

1. Run `npx hyperframes auth status` first, every time.
   - Run: `npx hyperframes auth status`
   - Verify: Verify that it shows a signed-in account, otherwise ask the person to run `npx hyperframes auth login` themselves.
2. Choose the template from the table by the person's topic and wait for their pick when more than one fits.
   - Run: `collage-explainer`
   - Verify: Verify that the pick is one of the slugs in the table, such as `collage-explainer`.
3. Pull it with `npx hyperframes templates pull <slug>`.
   - Run: `npx hyperframes templates pull <slug>`
   - Verify: Verify that `ls templates/<slug>/` lists the template and its `series/` folder.
4. Read `references/remix.md` and follow the template's `series/<series>/REMIX.md` through the storyboard and draft stops.
   - Run: `references/remix.md`
   - Verify: Verify that the person approved both stops before any render.

## Outputs

- Verify that the person approved both stops before any render.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that it shows a signed-in account, otherwise ask the person to run `npx hyperframes auth login` themselves | Ask the person to run `npx hyperframes billing subscribe --feature templates --skill style-sampling` and pull nothing meanwhile |
| Step 2 fails | The check did not hold: Verify that the pick is one of the slugs in the table, such as `collage-explainer` | Stop, read the output of `collage-explainer`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: Verify that `ls templates/<slug>/` lists the template and its `series/` folder | Stop, read the output of `npx hyperframes templates pull <slug>`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Verify that the person approved both stops before any render | Stop, read the output of `references/remix.md`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The pull is refused as a Pro feature | The account is on Free or signed out | Ask the person to run `npx hyperframes billing subscribe --feature templates --skill style-sampling` and pull nothing meanwhile |
| The style is none of the five | The request names a channel or film | Offer `reverse-any-video` or `hyperframes` with `references/look.md` and ask for one example video |
| A paid step is refused | The credit limit would be exceeded | Say what does not fit, ask before dropping it, and run the step again after the person runs the named `billing` command |
