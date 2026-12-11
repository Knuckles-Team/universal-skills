# US-EXPLAINER-VIDEO — Test contract

Each test reads committed files or runs a pure function over fixtures. None
reaches the network, a browser or a voice engine.

| Test ID | Requirement | Level | Setup and input | Expected observation |
|---|---|---|---|---|
| T-001 | US-EXPLAINER-VIDEO-R001 | Unit | `universal_skills/skills/explainer-video/SKILL.md` frontmatter and `pyproject.toml` | `test_frontmatter_is_portable_and_atomic` finds name equals folder, a trigger description of at most 400 characters, `domain: creative`, `skill_type: skill` and the catalog version. |
| T-002 | US-EXPLAINER-VIDEO-R002 | Unit | `narrate.py` pure functions; fixture script JSON | `test_beats_are_measured_and_deterministic` checks syllable counts, monotonic word times inside each sentence, exact sentence endpoints and the fixed gap. |
| T-003 | US-EXPLAINER-VIDEO-R003 | Unit | `resolve_engine` with monkeypatched probes | `test_engine_choice_prefers_provided_then_local` checks provided audio wins, a missing engine refuses with its hint, and no credential is read. |
| T-004 | US-EXPLAINER-VIDEO-R004 | Unit | `mix_audio.py` pure functions at a small sample rate | `test_mixer_is_deterministic_and_numeric` checks equal beds for equal seeds, a different bed for a different seed, the fade envelope and a numeric-only filter chain. |
| T-005 | US-EXPLAINER-VIDEO-R005 | Unit | `tile_grid`, `tile_url`, `compose_grid` with Pillow-generated fixture tiles | `test_tile_grid_wraps_clamps_and_caps` checks antimeridian wrap, polar clamping, the tile cap refusal and the stitched grid metrics. |
| T-006 | US-EXPLAINER-VIDEO-R006 | Unit | `tests/fixtures/explainer_video/commons_response.json` | `test_license_allowlist_filters_and_ledger` keeps free licenses only, drops undersized results, and the ledger entry names page, license, license URL and artist. |
| T-007 | US-EXPLAINER-VIDEO-R007 | Unit | `resolve_within`, `frame_times`, `build_ffmpeg_args`, `build_audit_args` | `test_render_guard_and_frame_times` rejects root escapes and absolute paths, checks exact frame times and an argument-list encode plan. |
| T-008 | US-EXPLAINER-VIDEO-R008 | Unit | the two template texts | `test_templates_are_pure_and_brand_free` finds the render contract and finds no clock read, unseeded randomness, timer or brand token. |
| T-009 | US-EXPLAINER-VIDEO-R009 | Unit | the five script texts | `test_scripts_have_safe_posture` finds no shell spawn, no `eval`, no TLS bypass and no embedded credential pattern. |
| T-010 | US-EXPLAINER-VIDEO-R010 | Integration | `narrate.py` CLI over a generated PCM fixture track | `test_cli_pipeline_writes_beats_offline` writes `beats.json` and `narration.wav` offline and the beat table matches the fixture duration. |

## Negative and boundary cases

- An empty `sentences` list and a non-integer zoom refuse at the CLI boundary.
- A latitude beyond the Mercator limit clamps; a tile grid over the cap refuses.
- A search response without `imageinfo` refuses; a non-free license records nothing.
- A request path of `../`, an encoded traversal or an absolute path refuses in the
  render server guard.
- An out-of-range tempo and an unknown foley kind refuse in the mixer.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-EXPLAINER-VIDEO-R001` | n/a: static frontmatter; the bound test reads the committed file and the portability gate refuses a malformed header | n/a: the catalog ships the skill through the existing entry point | n/a: one file with one reader | n/a: a malformed frontmatter fails the gate before any run | n/a: recompiling the spec block writes the same bytes | n/a: the description stays under 400 characters and the body under 500 lines | n/a: the skill grants nothing and holds no credential | n/a: deleting the skill folder, its spec family, the extra and the bumpversion stanza retires it |
| `US-EXPLAINER-VIDEO-R002` | n/a: an empty `sentences` list and an out-of-range `--speed` refuse by name | n/a: a missing voice engine refuses with the install hint (US-EXPLAINER-VIDEO-R003 owns the engine choice) | n/a: synthesis runs one sentence at a time in one process | n/a: a failed run exits non-zero before the mix step sees the table | n/a: a rerun recomputes the table from the same audio and writes equal bytes | n/a: per-sentence synthesis is bounded by the script length | n/a: the script reads no credential | n/a: the beat table is a run artifact; nothing migrates |
| `US-EXPLAINER-VIDEO-R003` | n/a: a missing or unreadable narration file refuses by name | n/a: provided audio needs no engine; the local engines are optional slots | n/a: one engine per run | n/a: a failed conversion exits non-zero before beats are written | n/a: a rerun re-times the same file | n/a: conversion is bounded by the converter's own exit | n/a: no key is read, stored or embedded | n/a: the seam only reads a user-supplied file |
| `US-EXPLAINER-VIDEO-R004` | n/a: an unknown event kind, a negative time or an out-of-range tempo refuses by name | n/a: ffmpeg is the only host tool and its absence refuses with a hint | n/a: synthesis is a single deterministic loop | n/a: a failed mix reports the encoder error and exits non-zero | n/a: the same arguments give the same bytes | n/a: the bed length is bounded by `--duration` | n/a: the mixer reads no credential | n/a: run artifacts; nothing migrates |
| `US-EXPLAINER-VIDEO-R005` | n/a: an unknown service, bad bounds, a non-integer zoom and an over-cap grid refuse by name | n/a: Pillow is the only optional import and its absence refuses with the extra hint | n/a: fetches run through a bounded pool of 4 workers | n/a: a permanently failing tile refuses the map instead of writing a partial image | n/a: each tile retries up to 3 attempts with exponential backoff | n/a: every fetch carries a 30-second timeout and the grid is capped | n/a: the honest user agent names the skill and no credential is sent | n/a: stitched maps are run artifacts; the ledger records them per run |
| `US-EXPLAINER-VIDEO-R006` | n/a: an unreadable search file or a response without image info refuses | n/a: nothing is fetched when the allowlist keeps nothing | n/a: downloads run through a bounded pool of 3 workers | n/a: a failed download exits non-zero before the ledger is written | n/a: each download retries up to 3 attempts with backoff | n/a: every download carries a 30-second timeout | n/a: the fetch sends no credential and never fabricates a browser user agent | n/a: fetched photos and ledger entries are run artifacts |
| `US-EXPLAINER-VIDEO-R007` | n/a: an out-of-range duration, fps or an odd frame size refuses by name | n/a: a missing ffmpeg or playwright refuses with the install hint | n/a: frames are captured in time order by one browser page | n/a: an encoder failure kills the pipe and exits non-zero without a master | n/a: a rerun re-seeks every frame and writes the same plan | n/a: the encoder wait is capped and the server shuts down in a finally block | n/a: the server binds loopback only and refuses any path outside the project root | n/a: renders are run artifacts and a rerun replaces the same output path |
| `US-EXPLAINER-VIDEO-R008` | n/a: a template missing the render contract fails the bound test before shipping | n/a: the templates are static files under the skill | n/a: a frame is a pure function of time | n/a: a missing asset rejects the readiness promise and the render refuses | n/a: the same time input paints the same frame | n/a: no template runs a timer | n/a: the templates fetch only same-project files | n/a: replacing the templates reverts the styles |
| `US-EXPLAINER-VIDEO-R009` | n/a: malformed input refuses at each CLI boundary | n/a: the posture test reads committed files only | n/a: the posture is a property of the script text | n/a: every failure path exits non-zero with a hint | n/a: no script retries a failing step on its own | n/a: the bound subprocess calls carry their own timeouts | n/a: no script spawns a shell, evaluates code or disables TLS verification | n/a: the scripts ship inside the skill folder |
| `US-EXPLAINER-VIDEO-R010` | n/a: a missing script or output argument refuses at the CLI boundary | n/a: the hot path needs no voice engine and no network | n/a: the CLI runs in one process | n/a: a failed run writes no beat table | n/a: a rerun writes equal bytes from the same fixture | n/a: the repository pytest gate caps each test at 60 seconds | n/a: the CLI reads no credential | n/a: deleting the test retires the proof, not the skill |

## Quality and release proof

`uv run --frozen --no-sync pytest tests/test_explainer_video.py -q` and the
repository gates: `uvx pre-commit run --all-files`, which include the atomicity,
frontmatter, budget, catalog, compile and full-suite hooks.
