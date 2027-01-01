# US-EXPLAINER-VIDEO — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

Add one atomic skill, `explainer-video`, that produces short narrated animated
explainer videos end to end. The skill folds two external prompt sources (a
"what if" science short prompt and an animated map explainer skill) into original,
brand-free content: two scene template families, five focused CLI scripts, a
license ledger, and offline unit tests. No existing skill is edited; the vendored
video-framework skills stay pinned upstream content.

## Technical Context

- **Language/Version**: Python 3.14 scripts (repo floor 3.12); HTML/JS scene templates
- **Primary Dependencies**: FFmpeg and a Chromium binary as host tools; Pillow and
  playwright as optional-extra pins already used by the catalog
- **Storage**: N/A; runs write project folders the agent chooses
- **Testing**: pytest, `tests/test_explainer_video.py`, fixtures under
  `tests/fixtures/explainer_video/`
- **Target Platform**: any agent harness that loads `SKILL.md` folders
- **Project Type**: content library with CLI scripts
- **Performance Goals**: skill body under 500 lines, description under 400 characters
- **Constraints**: atomic skill, portable frontmatter, free local defaults, no
  embedded credentials, no unpinned downloads, no brand references
- **Scale/Scope**: one new skill, one new spec family, one new extra

## Constitution Check

- R-I, a skill is atomic and portable: pass, one purpose (produce a narrated
  explainer video), portable frontmatter, no private data.
- R-II, paths are legal: pass, every new path is short kebab-case under the skill
  folder, `specs/explainer-video/` and `tests/`.
- R-III, the connector scaffold: not touched.

## Project Structure

```text
specs/explainer-video/spec.md                new: the spec family
specs/explainer-video/requirements.md        new: rows R001-R010
specs/explainer-video/test-spec.md           new: the test contract
specs/explainer-video/plan.md                new: this file
specs/explainer-video/tasks.md               new: one task per row
specs/explainer-video/research.md            new: grounding and the overlap search
specs/explainer-video/checklists/requirements.md  new: the landing checklist
specs/README.md                              existing: one index line
universal_skills/skills/explainer-video/skill.spec.yml  new: the step spec
universal_skills/skills/explainer-video/SKILL.md        new: compiled skill
universal_skills/skills/explainer-video/evals/prompts.jsonl  new: compiled prompts
universal_skills/skills/explainer-video/scripts/narrate.py      new
universal_skills/skills/explainer-video/scripts/stitch_tiles.py new
universal_skills/skills/explainer-video/scripts/fetch_archival.py new
universal_skills/skills/explainer-video/scripts/mix_audio.py    new
universal_skills/skills/explainer-video/scripts/render_video.py new
universal_skills/skills/explainer-video/references/production.md  new
universal_skills/skills/explainer-video/references/templates/explainer_scene.html  new
universal_skills/skills/explainer-video/references/templates/map_scene.html  new
tests/test_explainer_video.py                new: bound tests
tests/fixtures/explainer_video/              new: fixtures (JSON only)
pyproject.toml                               existing: one extra
.bumpversion.cfg                              existing: regenerated stanzas
```

World films add `scripts/film_brief.py`, `film_gates.py`, `cold_viewer.py`,
`world_film.py` and `page_audit.py`, the library `references/templates/world/`,
`references/film-recipe.md`, `references/example/`, `references/frames/` and
`tests/test_explainer_film.py`.

## Phase 0: Research

The grounding, the overlap search and the source review are in
[research.md](research.md). The lane review lives outside the repository.

## Phase 1: Design

The skill has one capability: produce a narrated animated explainer video. Two
scene styles (flat vector and animated map) are template families under that one
capability, so both genres share the narration, mixer and renderer instead of
duplicating them. Every script is a focused CLI with pure functions split from
its side effects; tests drive the pure functions and one CLI hot path with
fixtures. Fetched media never bypasses the license ledger.

### Design answers

- **Owner:** `explainer-video` owns narrated explainer production; asset
  manipulation stays with `creative-media`; framework rendering stays vendored.
- **Cohesion:** one deliverable (a master MP4 plus its beat table and ledger).
- **Dependency direction:** scripts import stdlib only; Pillow and playwright are
  guarded optional imports inside the two scripts that need them.
- **Interface depth:** focused CLIs, each with `--help`; the compiled steps name them.
- **Special cases:** provided narration replaces synthesis; map steps are
  optional for non-map topics; the audit sheet precedes every full render.
- **State:** none stored; every run writes the project folder it is given.
- **Environment:** no API key is read by any script; a paid voice enters only as
  a user-supplied file.

## Phase 2: Task approach

One task per row: the script or template, then its bound test. The spec family,
the skill folder, the tests, the extra and the bumpversion inventory land in the
same branch; the branch pushes for review, no merge.

## Complexity Tracking

none

## Build contract

`uv run --frozen --no-sync pytest tests/test_explainer_video.py tests/test_explainer_film.py -q` and
`uvx pre-commit run --all-files` through the validation wave wrapper.

## Production caller chain

The entry point `scion_sdk.connector` (`pyproject.toml:150`) exposes the skills
tree. The `install-universal` command (`pyproject.toml:145`) installs
`explainer-video/SKILL.md`; an agent loads it by name and runs the compiled
steps, which invoke the CLIs.

## Cross-repo seams

none
