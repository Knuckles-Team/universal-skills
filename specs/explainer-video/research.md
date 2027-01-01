# US-EXPLAINER-VIDEO — Research

## Grounding

- Requirement source: the lane review folded two external prompt sources (an animated science-short prompt and an animated map explainer skill) into original content; the rows own the capability from `specs/explainer-video/spec.md:1`.
- Entry point: `pyproject.toml:150` declares the `scion_sdk.connector` entry point that exposes the skills tree.
- Installer: `pyproject.toml:145` declares `install-universal`, which delivers every `SKILL.md` in the catalog.
- Skill compiler: `scripts/compile_skill_spec.py:38` (`planned_files`) compiles `skill.spec.yml` into `SKILL.md`, owned by `US-CONTENT-R009`.
- Spec model: `universal_skills/skill_spec.py:266` (`compile_skill`) inserts the steps block and writes `metadata.spec_digest`, owned by `US-CONTENT-R009.1`.
- Atomicity: the edict lives in `AGENTS.md:34` and the gate runs at `.pre-commit-config.yaml:125`.
- Budgets: `scripts/check_skill_budgets.py:25` caps the description at 400 characters and the body at 500 lines, owned by `US-CONTENT-R011`.
- Steps and recovery: `scripts/check_skill_steps.py:93` (`lint_skill`) requires the steps region and the Failure/Cause/Recovery table, owned by `US-CONTENT-R010`.
- Frontmatter: `scripts/check_frontmatter_portability.py:164` enforces the portable contract, owned by `US-CONTENT-R007.1`.
- Catalog structure: `.pre-commit-config.yaml:151` wires the catalog auditor over `universal_skills` with `--fail-on error`.
- Version parity: `scripts/gen_bumpversion.py:52` (`_normalize_version`) keeps one version per `SKILL.md`; the regenerated `.bumpversion.cfg` gains the new stanza.
- Overlap: `universal_skills/skills/creative-media/SKILL.md:1` owns asset manipulation and `universal_skills/skills/hyperframes/SKILL.md:1` owns the vendored rendering framework; neither owns producing a finished narrated explainer from a topic.
- Voice seam: `US-EXPLAINER-VIDEO-R003` keeps paid services outside the skill; no catalog skill serves text-to-speech today.

## Assumptions

- A-1: The default local voice must be a declared extra that resolves on this repository's Python floor. Status: decided D-2. Decision: the system voice command is the default and an importable local engine is a slot; the engine package named by the source material cannot be a declared extra because its metadata caps Python below this repository's floor.
- A-2: A second rendering framework would duplicate the vendored video-framework skills. Status: decided D-3. Decision: the skill ships a plain-browser-recording renderer and no vendored skill is edited.
- A-3: Fetched media must carry its license record without the skill redistributing the media. Status: decided D-5. Decision: the fetcher filters by a free-license allowlist and the ledger records source, license, license URL and artist per asset.
- A-4: Paid voices must stay optional and keyless inside the skill. Status: decided D-4. Decision: the skill embeds no vendor client; a paid voice enters only as a user-supplied audio file.

## Gap sweep

- crud: US-EXPLAINER-VIDEO-R002, US-EXPLAINER-VIDEO-R004, US-EXPLAINER-VIDEO-R005, US-EXPLAINER-VIDEO-R006
- consumers: US-EXPLAINER-VIDEO-R001
- config: n/a: the skill reads no setting; endpoints are script constants
- docs: US-EXPLAINER-VIDEO-R001, US-EXPLAINER-VIDEO-R008
- observability: n/a: runs print progress to stderr; no service logs or metrics
- security-privacy: US-EXPLAINER-VIDEO-R006, US-EXPLAINER-VIDEO-R007, US-EXPLAINER-VIDEO-R009
- performance: n/a: renders are batch jobs and the tile cap bounds fetch volume
- deploy: n/a: the skill ships in the existing package through the existing entry point
- non-goals: n/a: the skill produces the video and never publishes or uploads it

## Contradictions

- same-repo: C-1
- cross-repo-index: none found; `US-EXPLAINER-VIDEO-` is a new prefix with no clash in the index
- constitution: none found; R-I holds because the skill has one purpose and one trigger surface
- ecosystem-boundaries: none found; universal-skills owns skill content and no served operation is added
- C-1: The source material's render path duplicates the vendored video-framework role and its map fetch ignores licenses. Resolution: decided D-3 and D-5 (an original renderer and a license ledger)

## Alternatives

- Two skills, one per genre. Rejected: it duplicates the narration, mixer and renderer machinery across folders and splits one trigger surface in two.
- Extending `creative-media` with production steps. Rejected: its purpose is manipulating existing assets; adding production would break its atomicity.
- A second rendering framework beside the vendored one. Rejected: the vendored skills are byte-locked upstream content and the framework path needs a third-party account; the plain-browser path stays free and local.
- Declaring the source material's local engine package as an extra. Rejected: its metadata caps Python below this repository's floor, so a frozen lock would break.

## Decisions

- D-1: One atomic skill covers both genres through two scene template families, so the shared narration, mixer and renderer machinery stays in one place.
- D-2: The default local voice is the system voice command with an importable engine slot; the engine package named by the source material is not a declared extra, and the CLI slot keeps a generic name.
- D-3: The renderer is a plain-browser recording path (loopback server, frame seek, local video encoder pipe); the vendored rendering-framework skills stay untouched.
- D-4: Paid voices enter only as user-supplied narration files; the skill reads, stores or embeds no credential.
- D-5: Fetched media passes a free-license allowlist at fetch time and every asset keeps a ledger record; nothing bypasses the ledger.
- D-6: A project is shown by one case in a drawn world, not by its documentation. Two films painted from documents were measured and watched: 85 and 86 percent of their time stood still, the longest rests were 10.25 and 9.75 seconds, drawn things filled 11 to 38 percent of a shot, and most neighbouring shots differed by less than 9. The first world film rests in 19 percent, never over 3.75 seconds, and its least drawn shot has 41 percent.
- D-7: The limits stand between those two sets and are fixed: 4 seconds, 20 percent, 40 percent drawn, difference 9. The distance to the best old shot in drawn content is small (38 to 41 percent), so that gate alone proves little; the three together and the cold viewers decide.
- D-8: The slow drift of the camera does not count as an event, because a drift over a blank sheet would pass.
- D-9: A flagship film and a walkthrough are two films. A stranger needs one case and two minutes; a developer needs chapters, and only what is proven.
- D-10: An art director gave the first world film 3, 3, 2 and 3: things floated beside hands, figures stood for long in one pose, and words were cut by boxes. So the kit has one way to hold a thing, and the gate asks the page for exactly these faults. Its limits are times, because something that flies past is no fault.

## Replaced rows

The rows of the painted documentation sheet left the spec together with its code. Old commit trailers resolve through `.config/spec-aliases.toml`.

| Old rows | Now | Why |
|---|---|---|
| R011, R051 | US-EXPLAINER-VIDEO-R055 | A project is shown in one drawn world with its case in data; the painted documentation sheet is gone. |
| R012, R022, R026, R032, R033, R035, R041, R043, R044, R046, R050 | US-EXPLAINER-VIDEO-R056 | The film is written from a brief with one case and sourced facts; no sentence is derived from a document. |
| R017, R018, R020, R023, R025, R027, R039, R052 | US-EXPLAINER-VIDEO-R057 | Text on the picture is measured in pixels, words and contrast for every film, not by rules for one sheet. |
| R013, R019, R021, R024, R030, R031, R038, R042, R045, R049, R053, R054 | US-EXPLAINER-VIDEO-R058 | Rest, drawn content and likeness of the painted picture are measured; rules for sheets, drills and holds have no object any more. |
| R028 | US-EXPLAINER-VIDEO-R060 | The build of sheets is gone; the master follows the gates of the film. |
| R015 | US-EXPLAINER-VIDEO-R062 | The skill teaches the world film; the section on repository sheets is gone. |

## Review

- Author: Qwen4 (opencode) lane agent
- Reviewer: the lane reviewer agent, independent of the author, before the branch lands
- R-1: Step 3's recovery said "raise the zoom" when the tile cap trips, but raising the zoom grows the grid. Closed by: US-EXPLAINER-VIDEO-R005
- R-2: The license matcher accepted "CC BY-NC" through the "cc by" prefix and would have fetched non-free media. Closed by: US-EXPLAINER-VIDEO-R006
- R-3: The bed's event RNG used the process-randomized `hash()`, breaking byte determinism. Closed by: US-EXPLAINER-VIDEO-R004
- R-4: The ledger stringified the license-URL metadata object instead of extracting its value. Closed by: US-EXPLAINER-VIDEO-R006
- R-5: The engine slot was named after the source material's package, leaking a third-party brand into the CLI surface. Closed by: decided D-2
- R-6: The source render path's macOS-only GPU flags and hardcoded encoder fallbacks had no cross-platform equivalent. Closed by: US-EXPLAINER-VIDEO-R007
