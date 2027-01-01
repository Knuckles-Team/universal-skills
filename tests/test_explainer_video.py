"""explainer-video: automated tests for the spec rows (US-EXPLAINER-VIDEO).

Every test reads committed files, runs a pure function over fixtures, or
enters a script CLI in-process. No test reaches the network, a browser or a
voice engine.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import importlib.util
import io
import json
import math
import re
import subprocess
import sys
import tomllib
import urllib.parse
import wave
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "universal_skills" / "skills" / "explainer-video"
SCRIPTS = SKILL_DIR / "scripts"
TEMPLATES = SKILL_DIR / "references" / "templates"
FIXTURES = Path(__file__).resolve().parent / "fixtures" / "explainer_video"


def _load_module(stem: str):
    """Import one skill script by path without touching the package tree."""
    name = f"explainer_video_{stem}"
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{stem}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def skill_text() -> str:
    return (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")


@pytest.mark.spec("US-EXPLAINER-VIDEO-R001")
def test_frontmatter_is_portable_and_atomic(skill_text: str) -> None:
    """R001: one atomic skill with portable frontmatter and catalog parity."""
    frontmatter = yaml.safe_load(skill_text.split("---")[1])
    assert frontmatter["name"] == "explainer-video"
    assert frontmatter["name"] == SKILL_DIR.name
    assert len(frontmatter["description"]) <= 400
    assert "use when" in frontmatter["description"].lower()
    meta = frontmatter["metadata"]
    assert meta["domain"] == "creative"
    assert meta["skill_type"] == "skill"
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert meta["version"] == pyproject["project"]["version"]
    body = skill_text.split("---", 2)[2]
    assert "### Step " not in body
    assert "depends_on" not in body
    assert "<!-- spec:begin -->" in skill_text
    assert "<!-- spec:end -->" in skill_text
    assert "spec_digest" in meta


@pytest.mark.spec("US-EXPLAINER-VIDEO-R002")
def test_beats_are_measured_and_deterministic(tmp_path: Path) -> None:
    """R002: syllable weights, exact sentence spans, measured word times."""
    narrate = _load_module("narrate")
    assert narrate.count_syllables("sun") == 1
    assert narrate.count_syllables("sea") == 1
    assert narrate.count_syllables("simple") == 2
    assert narrate.count_syllables("happy") == 2
    assert narrate.count_syllables("...") == 1

    pieces = narrate.allocate_span([1.0, 3.0], 0.0, 4.0)
    assert pieces == [(0.0, 1.0), (1.0, 4.0)]
    with pytest.raises(narrate.NarrateError):
        narrate.allocate_span([0.0, 0.0], 0.0, 4.0)
    with pytest.raises(narrate.NarrateError):
        narrate.allocate_span([1.0], 2.0, 1.0)

    sentences = [
        {"beat": "hook", "text": "The sun vanished."},
        {"beat": "stat", "text": "Light left."},
    ]
    spans = [(0.0, 2.0), (2.24, 3.44)]
    beats = narrate.build_beats(sentences, spans)
    assert beats == narrate.build_beats(sentences, spans)
    assert beats["duration"] == 3.44
    first = beats["sentences"][0]
    assert first["beat"] == "hook"
    words = first["words"]
    assert words[0]["start"] == 0.0
    assert words[-1]["end"] == 2.0
    starts = [w["start"] for w in words]
    assert starts == sorted(starts)
    for word in words:
        assert word["syllables"] >= 1
        assert word["end"] >= word["start"]

    # Measured spans: two 0.5s sentence wavs with a 0.24s breath gap.
    sentence_dir = tmp_path / "sentences"
    sentence_dir.mkdir()
    for index in range(2):
        with wave.open(str(sentence_dir / f"s{index:03d}.wav"), "wb") as handle:
            handle.setnchannels(1)
            handle.setsampwidth(2)
            handle.setframerate(22050)
            handle.writeframes(b"\x00\x40" * (22050 // 2))
    measured, pcm, rate = narrate.measured_spans(sentences, tmp_path, 0.24)
    assert measured[0] == pytest.approx((0.0, 0.5))
    assert measured[1] == pytest.approx((0.74, 1.24))
    assert rate == 22050
    assert len(pcm) == 2 * 22050 + int(0.24 * 22050) * 2


@pytest.mark.spec("US-EXPLAINER-VIDEO-R003")
def test_engine_choice_prefers_provided_then_local(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """R003: provided audio wins, missing engines refuse, no credential is read."""
    narrate = _load_module("narrate")
    monkeypatch.setattr(narrate, "local_engine_importable", lambda: True)
    monkeypatch.setattr(narrate, "espeak_path", lambda: "/usr/bin/espeak-ng")
    voice = tmp_path / "voice.wav"
    with wave.open(str(voice), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(22050)
        handle.writeframes(b"\x00\x00" * 100)
    assert narrate.resolve_engine("auto", voice) == "provided"
    with pytest.raises(narrate.NarrateError):
        narrate.resolve_engine("provided", None)
    with pytest.raises(narrate.NarrateError):
        narrate.resolve_engine("auto", tmp_path / "missing.wav")
    assert narrate.resolve_engine("auto", None) == "local"
    assert narrate.resolve_engine("espeak", None) == "espeak"
    monkeypatch.setattr(narrate, "local_engine_importable", lambda: False)
    monkeypatch.setattr(narrate, "espeak_path", lambda: None)
    with pytest.raises(narrate.NarrateError, match="local neural engine"):
        narrate.resolve_engine("local", None)
    with pytest.raises(narrate.NarrateError, match="espeak-ng"):
        narrate.resolve_engine("espeak", None)
    with pytest.raises(narrate.NarrateError):
        narrate.resolve_engine("auto", None)
    source = (SCRIPTS / "narrate.py").read_text(encoding="utf-8")
    assert "environ" not in source
    assert "api_key" not in source.lower()


@pytest.mark.spec("US-EXPLAINER-VIDEO-R004")
def test_mixer_is_deterministic_and_numeric(tmp_path: Path) -> None:
    """R004: seeded bed equality, fades, numeric-only filter chain, refusals."""
    mix = _load_module("mix_audio")
    base = mix.synth_bed(1.0, 7, 102.0, [], 8000)
    again = mix.synth_bed(1.0, 7, 102.0, [], 8000)
    other_seed = mix.synth_bed(1.0, 8, 102.0, [], 8000)
    assert base == again
    assert base != other_seed
    assert len(base) == 8000
    assert base[0] == 0.0
    assert base[-1] == 0.0
    with_event = mix.synth_bed(1.0, 7, 102.0, [{"kind": "whoosh", "t": 0.2}], 8000)
    assert with_event != base
    with pytest.raises(mix.MixError, match="unknown"):
        mix.validate_event([{"kind": "boom", "t": 0.0}])
    with pytest.raises(mix.MixError):
        mix.synth_bed(1.0, 7, 400.0, [], 8000)
    with pytest.raises(mix.MixError):
        mix.synth_bed(0.0, 7, 102.0, [], 8000)
    chain = mix.pace_filter(0.0, 90.0, 3200.0)
    assert "highpass=f=90.0" in chain
    assert "equalizer=f=3200.0" in chain
    assert "volume=0.0dB" in chain
    assert "alimiter=limit=0.95" in chain
    with pytest.raises(mix.MixError):
        mix.pace_filter(30.0, 90.0, 3200.0)
    with pytest.raises(mix.MixError):
        mix.pace_filter(0.0, 10.0, 3200.0)
    bed = tmp_path / "bed.wav"
    mix.write_bed_wav(bed, base[:100], 8000)
    with wave.open(str(bed), "rb") as handle:
        assert handle.getframerate() == 8000
        assert handle.getnchannels() == 1
        assert handle.getnframes() == 100


@pytest.mark.spec("US-EXPLAINER-VIDEO-R047")
def test_the_bed_is_gentle_and_synced_to_the_narration() -> None:
    """R047: low soft mallets, a breeze wash, sparse beats, anchor swells."""
    import random

    mix = _load_module("mix_audio")
    # The mallet and the swell both rise from silence, so no beat clicks.
    assert mix._mallet(220.0, 0.0) == 0.0
    assert mix._mallet(220.0, 0.37) > 0.0
    assert mix._swell(1.0, 0.0) == 0.0
    assert mix._swell(1.0, 0.25) > 0.0
    assert mix._swell(1.0, 4.0) == 0.0
    # The mallets sit under the voice's range: never a high piano key.
    for offset in (0, 3, 5, 7, 10):
        assert mix._note_freq(-12 + offset) <= 400.0
    # Mallets are a sparse, deterministic subset of the beats, not every beat.
    pattern = mix._mallet_pattern(40, random.Random(3))
    assert len(pattern) == 40
    assert any(pattern) and not all(pattern)
    assert pattern == mix._mallet_pattern(40, random.Random(3))
    # The breeze is deterministic, bounded and slow.
    breeze = mix._breeze(4000, 4000, random.Random(3))
    assert breeze == mix._breeze(4000, 4000, random.Random(3))
    assert all(abs(value) <= 0.05 for value in breeze)
    # An anchor changes the bed only around its own time.
    rate = 8000
    base = mix.synth_bed(10.0, 7, 102.0, [], rate)
    anchored = mix.synth_bed(10.0, 7, 102.0, [], rate, anchors=[3.0])
    assert anchored != base
    near = slice(int(3.0 * rate), int(5.5 * rate))
    far = slice(int(6.5 * rate), int(9.0 * rate))
    assert anchored[near] != base[near]
    assert anchored[far] == base[far]
    # A malformed anchor refuses by name.
    with pytest.raises(mix.MixError):
        mix.synth_bed(6.0, 7, 102.0, [], rate, anchors=[-1.0])


@pytest.mark.spec("US-EXPLAINER-VIDEO-R005")
def test_tile_grid_wraps_clamps_and_caps() -> None:
    """R005: antimeridian wrap, polar clamp, tile cap, service and zoom refusals."""
    stitch = _load_module("stitch_tiles")
    grid = stitch.tile_grid(10.0, -10.0, 170.0, -170.0, 2)
    assert grid["wrap"] is True
    assert grid["cols"] >= 2
    assert stitch.tile_url("osm", 2, -1, 5) == stitch.tile_url("osm", 2, 3, 5)
    assert stitch.tile_url("osm", 2, 4, 5) == stitch.tile_url("osm", 2, 0, 5)
    polar = stitch.tile_grid(89.9, 80.0, -10.0, 10.0, 4)
    assert polar["y0"] == 0
    with pytest.raises(stitch.StitchError, match="cap"):
        stitch.tile_grid(85.0, -85.0, -180.0, 180.0, 12)
    with pytest.raises(stitch.StitchError):
        stitch.tile_url("nope", 2, 0, 0)
    with pytest.raises(stitch.StitchError):
        stitch.tile_grid(10.0, -10.0, 0.0, 10.0, "3")
    with pytest.raises(stitch.StitchError):
        stitch.tile_grid(10.0, -10.0, 0.0, 10.0, 25)
    configs = stitch.normalize_configs(
        {"maps": [{"name": "m", "service": "osm", "bounds": [0, 0, 1, 1], "zoom": 2}]}
    )
    assert configs[0]["service"] == "osm"
    with pytest.raises(stitch.StitchError):
        stitch.normalize_configs(
            {
                "maps": [
                    {"name": "m", "service": "nope", "bounds": [0, 0, 1, 1], "zoom": 2}
                ]
            }
        )
    from PIL import Image

    def tile_blob(color: tuple[int, int, int]) -> bytes:
        image = Image.new("RGB", (32, 32), color)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        return buffer.getvalue()

    stitched = stitch.compose_grid(
        [[tile_blob((255, 0, 0)), tile_blob((0, 0, 255))]], tile_px=32
    )
    image = Image.open(io.BytesIO(stitched))
    assert image.size == (64, 32)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R006")
def test_license_allowlist_filters_and_ledger() -> None:
    """R006: free-license allowlist, minimum width, ledger fields, refusals."""
    fetch = _load_module("fetch_archival")
    raw = json.loads((FIXTURES / "commons_response.json").read_text(encoding="utf-8"))
    results = fetch.parse_results(raw)
    assert len(results) == 5
    assert fetch.license_kind("CC BY 4.0") == "CC BY"
    assert fetch.license_kind("CC BY-SA 4.0") == "CC BY-SA"
    assert fetch.license_kind("CC0 1.0") == "CC0"
    assert fetch.license_kind("Public domain") == "public domain"
    assert fetch.license_kind("CC BY-NC 2.0") is None
    assert fetch.license_kind("All rights reserved") is None
    kept = fetch.select_free(results, min_width=1000, limit=5)
    kept_titles = {item["title"] for item in kept}
    assert kept_titles == {
        "File:Old harbor cranes.jpg",
        "File:Container terminal aerial.png",
        "File:Rail yard 1962.jpg",
    }
    assert "File:News clip still.jpg" not in kept_titles
    assert "File:Small thumbnail.jpg" not in kept_titles
    entry = fetch.ledger_entry(kept[0], "00-old-harbor-cranes.jpg")
    assert entry["kind"] == "archival_photo"
    assert entry["file"] == "00-old-harbor-cranes.jpg"
    assert entry["source"].startswith("https://commons.wikimedia.org/")
    assert entry["license"] == "CC BY 4.0"
    assert entry["license_url"].startswith("https://creativecommons.org/")
    assert entry["artist"] == "Harbor Archive"
    with pytest.raises(fetch.FetchError):
        fetch.parse_results({"query": {"pages": {"1": {"title": "File:X.jpg"}}}})
    with pytest.raises(fetch.FetchError):
        fetch.parse_results("not a response")


@pytest.mark.spec("US-EXPLAINER-VIDEO-R007")
def test_render_guard_and_frame_times(tmp_path: Path) -> None:
    """R007: root containment, exact frame times, argument-list encode plans."""
    render = _load_module("render_video")
    root = tmp_path / "project"
    root.mkdir()
    inside = render.resolve_within(root, "scene.html")
    assert inside == (root / "scene.html").resolve()
    for bad in (
        "../escape.html",
        "/etc/passwd",
        "sub/../../escape",
        "a\x00b",
        "C:\\windows\\x",
    ):
        with pytest.raises(render.RenderError):
            render.resolve_within(root, bad)
    encoded = urllib.parse.unquote("%2e%2e%2fescape.html")
    assert encoded == "../escape.html"
    with pytest.raises(render.RenderError):
        render.resolve_within(root, encoded)
    source = (SCRIPTS / "render_video.py").read_text(encoding="utf-8")
    assert "unquote" in source
    times = render.frame_times(1.0, 30)
    assert times == [i / 30 for i in range(30)]
    assert times[0] == 0.0
    with pytest.raises(render.RenderError):
        render.frame_times(0.0, 30)
    with pytest.raises(render.RenderError):
        render.frame_times(2.0, 0)
    with pytest.raises(render.RenderError):
        render.frame_times(4000.0, 30)
    args = render.build_ffmpeg_args(
        "ffmpeg", tmp_path / "out.mp4", 30, 1920, 1080, 18, tmp_path / "mix.wav"
    )
    assert isinstance(args, list)
    assert "pipe:0" in args
    assert args[args.index("-framerate") + 1] == "30"
    assert "aac" in args
    assert str(tmp_path / "mix.wav") in args
    without_audio = render.build_ffmpeg_args(
        "ffmpeg", tmp_path / "out.mp4", 30, 1920, 1080, 18, None
    )
    assert "aac" not in without_audio
    with pytest.raises(render.RenderError):
        render.build_ffmpeg_args("ffmpeg", tmp_path / "o.mp4", 30, 1921, 1080, 18, None)
    audit = render.build_audit_args(
        "ffmpeg", "stills/%04d.png", tmp_path / "a.jpg", 4, 2
    )
    assert any("tile=4x2" in part for part in audit)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R008")
def test_templates_are_pure_and_brand_free() -> None:
    """R008: render contract present, no clock/randomness/timers/network/brands."""
    templates = sorted(TEMPLATES.glob("*.html"))
    assert [t.name for t in templates] == [
        "explainer_scene.html",
        "map_scene.html",
        "repo_scene.html",
    ]
    forbidden = [
        r"Date\.now",
        r"new\s+Date",
        r"Math\.random",
        r"setTimeout",
        r"setInterval",
        r"requestAnimationFrame",
        r"https?://",
    ]
    for template in templates:
        text = template.read_text(encoding="utf-8")
        lowered = text.lower()
        assert "window.renderattime" in lowered
        assert "__assets_ready" in lowered
        # A full-bleed layer that shifts its background-position tiles the
        # gradient and opens a seam band across the frame (the pilot-1
        # top-band glitch); full-bleed paint must stay static.
        assert "style.backgroundposition" not in lowered
        for pattern in forbidden:
            assert not re.search(pattern, lowered, re.IGNORECASE), (
                template.name,
                pattern,
            )
    # The forbidden source names are held here only as SHA-256 digests of their
    # lowercased words, so this repository carries no name in any text. Every
    # skill text file is tokenized into lowercase words; a word whose digest
    # is in the set fails the row.
    forbidden_digests = frozenset(
        {
            "a1291cd5d52da6abdd6c775ddfa5ae487c207362997f3d890073bb141cb27e91",
            "b675469b940b1853ca2b177b23048bc3275f45949864ce82cbdadc786109c192",
            "d808cfd66215b9ca25d0d02778e1931c7055e2a21bde4a695b9df4ab522ff3cf",
            "49dc32d144254d01d855278512b3136d081d8b3e48635d1d2da759d7257432b2",
            "e0e2087b3efad83c23c899efb0059a16d9ee9d4ef51349c6066548b8d01f1ab8",
            "e853b4e183ed08708fa41b2f88448464fcfd3b5e1b60d5ab5be260189df707b0",
            "17b7a45dc3a95bfd7c0d4c5963b75f2bd2c962eb04b50d50c086c3dc2e260fea",
            "8d4321d936320802386311d254c4af52951abb880b47fb077edf3d89c150b289",
            "0fb9765e58d296e5762b8a9d884224cf812f739f2815b12625bfc9c309486a4e",
            "241c1e30ed886aa4a8f4248024be2ca1a221fe9773b52e2dca7891ff5771f399",
            "3cb882789f1a7e5703b1839f76b6e83b4990fe267e9164e37675881029f06e19",
            "17057013652043f033655cb83d71ffc0d2423034c4f47d5bbb32bb61b3be4448",
            "daff83a772d898879e4ae8fe8a2a213ea91b67c826f4a9806a46d82b5eb53cfb",
        }
    )
    text_files = sorted(SKILL_DIR.rglob("*.md")) + sorted(SKILL_DIR.rglob("*.html"))
    for path in text_files:
        lowered = path.read_text(encoding="utf-8").lower()
        for word in re.findall(r"[a-z]+", lowered):
            digest = hashlib.sha256(word.encode("utf-8")).hexdigest()
            assert digest not in forbidden_digests, (path.name, digest)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R009")
def test_scripts_have_safe_posture() -> None:
    """R009: no shell spawn, no eval, no TLS bypass, no embedded credential."""
    scripts = sorted(SCRIPTS.glob("*.py"))
    assert len(scripts) == 6
    forbidden = [
        r"shell\s*=\s*True",
        r"os\.system",
        r"os\.popen",
        r"(?<!\.)\beval\(",
        r"(?<!\.)\bexec\(",
        r"verify\s*=\s*False",
        r"_create_unverified_context",
        r"(api[_-]?key|secret|token)\s*=\s*[\"'][A-Za-z0-9_\-]{8,}",
    ]
    for script in scripts:
        text = script.read_text(encoding="utf-8")
        for pattern in forbidden:
            assert not re.search(pattern, text), (script.name, pattern)
        assert "sys.exit(main())" in text


@pytest.mark.spec("US-EXPLAINER-VIDEO-R010")
def test_cli_pipeline_writes_beats_offline(tmp_path: Path) -> None:
    """R010: the narrate CLI hot path writes beats and audio with no network."""
    narrate = _load_module("narrate")
    scaffold = tmp_path / "script.json"
    rc = narrate.main(
        ["--init", "--topic", "What if the Sun vanished?", "--out", str(scaffold)]
    )
    assert rc == 0
    script = json.loads(scaffold.read_text(encoding="utf-8"))
    assert script["topic"] == "What if the Sun vanished?"
    assert len(script["sentences"]) >= 3
    assert narrate.normalize_sentences(script["sentences"]) == script["sentences"]

    voice = tmp_path / "voice.wav"
    with wave.open(str(voice), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(22050)
        handle.writeframes(b"\x00\x40" * 22050)
    minimal = tmp_path / "minimal.json"
    minimal.write_text(
        json.dumps(
            {
                "sentences": [
                    {"beat": "hook", "text": "The sun vanished."},
                    {"beat": "stat", "text": "Light left."},
                ]
            }
        ),
        encoding="utf-8",
    )
    out_dir = tmp_path / "assets"
    rc = narrate.main(
        [
            "--script",
            str(minimal),
            "--out-dir",
            str(out_dir),
            "--narration",
            str(voice),
        ]
    )
    assert rc == 0
    beats = json.loads((out_dir / "beats.json").read_text(encoding="utf-8"))
    assert beats["engine"] == "provided"
    assert beats["duration"] == 1.0
    assert len(beats["sentences"]) == 2
    assert beats["sentences"][0]["start"] == 0.0
    assert beats["sentences"][-1]["end"] == 1.0
    for sentence in beats["sentences"]:
        starts = [word["start"] for word in sentence["words"]]
        assert starts == sorted(starts)
    assert (out_dir / "narration.wav").is_file()
    with wave.open(str(out_dir / "narration.wav"), "rb") as handle:
        assert handle.getframerate() == 22050
        assert handle.getnframes() == 22050


def _fixture_repo(tmp_path: Path) -> Path:
    """A tiny repository tree: README lead, install line, SVG, specs."""
    repo = tmp_path / "demo-engine"
    (repo / "docs" / "assets").mkdir(parents=True)
    (repo / "specs" / "family-a").mkdir(parents=True)
    (repo / "README.md").write_text(
        "# Demo Engine\n\n"
        "Demo engine is a small example engine for testing the readers.\n\n"
        "Install it with pip install demo-engine and read the docs.\n",
        encoding="utf-8",
    )
    (repo / "docs" / "assets" / "demo-architecture.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg"><rect width="4" height="4"/></svg>\n',
        encoding="utf-8",
    )
    (repo / "specs" / "family-a" / "requirements.md").write_text(
        "# rows\n\n"
        "| ID | Requirement | Acceptance |\n|---|---|---|\n"
        "| `DEMO-R001` | one | two |\n"
        "| `DEMO-R002` | three | four |\n"
        "| `DEMO-R003` | five | six |\n",
        encoding="utf-8",
    )
    return repo


def _fixture_catalogue(tmp_path: Path) -> Path:
    path = tmp_path / "questions.md"
    path.write_text(
        "# Questions\n\n"
        "## UC-Q1 — Demo walk\n\n"
        "### Hop chain\n\n"
        "| # | Node | Class | What | Join |\n|---|---|---|---|---|\n"
        "| 1 | `demo-engine` | Widget | a | EXISTS · J01 |\n"
        "| 2 | `demo-store` | Shelf | b | EXISTS · J02 |\n"
        "| 3 | `demo-api` | Gate | c | INFERRABLE |\n"
        "| 4 | `demo-ui` | Pane | d | MISSING · gap:x |\n"
        "| 5 | `demo-cli` | Run | e | EXISTS · J05 |\n"
        "| 6 | `demo-end` | End | f | EXISTS · J06 |\n",
        encoding="utf-8",
    )
    return path


@pytest.mark.spec("US-EXPLAINER-VIDEO-R011")
def test_repo_readers_ground_in_the_repository(tmp_path: Path) -> None:
    """T-012: the readers ground in README, docs SVG, specs and catalogue."""
    narrate = _load_module("narrate")
    repo = _fixture_repo(tmp_path)
    assert narrate.repo_readme_lead(repo).startswith("Demo engine is a small")
    assert narrate.repo_architecture_svg(repo) == "docs/assets/demo-architecture.svg"
    counts = narrate.repo_spec_counts(repo)
    assert counts == {"families": [{"family": "family-a", "rows": 3}], "total_rows": 3}
    assert narrate.repo_install_command(repo) == "pip install demo-engine"
    chain = narrate.usecase_chain(_fixture_catalogue(tmp_path), "demo-engine")
    assert chain["question"] == "UC-Q1"
    assert [hop["node"] for hop in chain["hops"]] == [
        "demo-engine",
        "demo-store",
        "demo-api",
        "demo-ui",
        "demo-cli",
    ]
    assert chain["hops"][0]["join"] == "EXISTS"
    with pytest.raises(narrate.NarrateError):
        narrate.usecase_chain(_fixture_catalogue(tmp_path), "nowhere")


@pytest.mark.spec("US-EXPLAINER-VIDEO-R012")
def test_repository_scaffold_is_varied_and_scene_bound(tmp_path: Path) -> None:
    """T-013: the scaffold declares a scene per sentence and stays varied."""
    narrate = _load_module("narrate")
    repo = _fixture_repo(tmp_path)
    out = tmp_path / "script.json"
    rc = narrate.main(
        [
            "--init",
            "--style",
            "repository",
            "--repo",
            str(repo),
            "--usecases",
            str(_fixture_catalogue(tmp_path)),
            "--want",
            "demo-engine",
            "--out",
            str(out),
        ]
    )
    assert rc == 0
    script = json.loads(out.read_text(encoding="utf-8"))
    assert script["style"] == "repository"
    sentences = script["sentences"]
    assert len(sentences) >= 5
    kinds = [sentence["scene"]["kind"] for sentence in sentences]
    assert len(set(kinds)) >= 4
    assert set(kinds) >= {"title", "diagram", "stat", "chain", "terminal", "endcard"}
    for sentence in sentences:
        assert sentence["scene"]["ref"]
        assert sentence["source"]
    chain = next(s for s in sentences if s["scene"]["kind"] == "chain")
    assert chain["scene"]["ref"] == "catalogue:UC-Q1"


@pytest.mark.spec("US-EXPLAINER-VIDEO-R012")
def test_scene_schema_is_validated(tmp_path: Path) -> None:
    """T-014: every scene is validated; repository style needs one per sentence."""
    narrate = _load_module("narrate")
    plain = [{"text": "one", "beat": "hook"}, {"text": "two"}]
    assert narrate.normalize_sentences(plain) == [
        {"beat": "hook", "text": "one"},
        {"beat": None, "text": "two"},
    ]
    scene = {"kind": "quote", "ref": "sentence-1"}
    kept = narrate.normalize_sentences([{"text": "one", "scene": scene}])
    assert kept == [{"beat": None, "text": "one", "scene": scene}]
    with pytest.raises(narrate.NarrateError, match="kind"):
        narrate.normalize_sentences(
            [{"text": "x", "scene": {"kind": "nope", "ref": "r"}}]
        )
    with pytest.raises(narrate.NarrateError, match="ref"):
        narrate.normalize_sentences([{"text": "x", "scene": {"kind": "quote"}}])
    with pytest.raises(narrate.NarrateError, match="no scene"):
        narrate.normalize_sentences([{"text": "x"}], require_scene=True)
    with pytest.raises(narrate.NarrateError, match="bare string"):
        narrate.normalize_sentences(["x"], require_scene=True)
    beats = narrate.build_beats(kept, [(0.0, 1.0)])
    assert beats["sentences"][0]["scene"] == scene


def _png_bytes(image) -> bytes:
    import io

    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def _gradient_png() -> bytes:
    from PIL import Image

    image = Image.new("RGB", (64, 64))
    for x in range(64):
        for y in range(64):
            image.putpixel((x, y), (x * 4 % 256, y * 4 % 256, 128))
    return _png_bytes(image)


def _checker_png() -> bytes:
    from PIL import Image

    image = Image.new("RGB", (64, 64), (0, 0, 0))
    for x in range(0, 64, 8):
        for y in range(0, 64, 8):
            if (x // 8 + y // 8) % 2 == 0:
                for dx in range(8):
                    for dy in range(8):
                        image.putpixel((x + dx, y + dy), (255, 255, 255))
    return _png_bytes(image)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R013")
def test_variety_gate_names_the_span() -> None:
    """T-015: the cap and the stalled-frame refusals name their time span.

    Under R043 the cap counts runs of one visual identity, and stills of
    consecutive beats sharing a visual are the intended hold.
    """
    render = _load_module("render_video")
    roles = {"labels": ["docs/assets/roles.svg"]}
    uql = {"labels": ["docs/assets/uql-funnel.svg"]}
    manifest = {
        "beats": [
            {"start": 0.0, "end": 8.0, "scene": {"kind": "title", "data": {}}},
            {"start": 8.0, "end": 22.0, "scene": {"kind": "diagram", "data": roles}},
            {"start": 22.0, "end": 34.0, "scene": {"kind": "diagram", "data": roles}},
            {"start": 34.0, "end": 40.0, "scene": {"kind": "diagram", "data": uql}},
        ]
    }
    spans = render.scene_spans(manifest)
    assert spans == [
        {"kind": "title", "visual": "kind:title", "start": 0.0, "end": 8.0},
        {
            "kind": "diagram",
            "visual": "svg:docs/assets/roles.svg",
            "start": 8.0,
            "end": 34.0,
        },
        {
            "kind": "diagram",
            "visual": "svg:docs/assets/uql-funnel.svg",
            "start": 34.0,
            "end": 40.0,
        },
    ]
    assert render.visual_at(manifest, 10.0) == "svg:docs/assets/roles.svg"
    # R049: a beat that declares a deep-dive sheet holds the sheet — the
    # SVG the viewer sees — not the overview beneath it.
    deep = {
        "labels": ["docs/assets/roles.svg"],
        "detail": "docs/assets/roles-deep.svg",
    }
    deep_manifest = {
        "beats": [
            {"start": 0.0, "end": 5.0,
             "scene": {"kind": "diagram", "data": deep}}
        ]
    }
    assert render.scene_spans(deep_manifest)[0]["visual"] == (
        "svg:docs/assets/roles-deep.svg"
    )
    findings = render.variety_findings(
        spans, [1.0, 9.0], [_gradient_png(), _checker_png()], 12.0, 6
    )
    assert len(findings) == 1
    assert "svg:docs/assets/roles.svg" in findings[0]
    assert "from 8.00s to 34.00s" in findings[0]
    stalled = render.variety_findings(
        [], [1.0, 2.0], [_gradient_png(), _gradient_png()], 12.0, 6
    )
    assert len(stalled) == 1
    assert "1.00s" in stalled[0] and "2.00s" in stalled[0]
    # R043: stills of consecutive beats sharing one visual are the intended
    # hold, exempt from the distance gate; across visuals they still refuse.
    assert (
        render.variety_findings(
            spans,
            [10.0, 20.0],
            [_gradient_png(), _gradient_png()],
            60.0,
            6,
            ["svg:docs/assets/roles.svg", "svg:docs/assets/roles.svg"],
        )
        == []
    )
    assert len(
        render.variety_findings(
            spans,
            [10.0, 36.0],
            [_gradient_png(), _gradient_png()],
            60.0,
            6,
            ["svg:docs/assets/roles.svg", "svg:docs/assets/uql-funnel.svg"],
        )
    ) == 1
    assert (
        render.variety_findings(
            spans,
            [1.0, 9.0, 23.0],
            [_gradient_png(), _checker_png(), _gradient_png()],
            30.0,
            6,
        )
        == []
    )
    assert (
        render.hamming(render.dhash(_gradient_png()), render.dhash(_gradient_png()))
        == 0
    )
    assert (
        render.hamming(render.dhash(_gradient_png()), render.dhash(_checker_png())) >= 6
    )
    # R013 floor: a visual that flashes by under the floor refuses too, the
    # floor and the span both named; a span that rests at the floor passes.
    flashed = render.variety_findings(
        [
            {
                "kind": "diagram",
                "visual": "svg:docs/assets/roles.svg",
                "start": 0.0,
                "end": 2.0,
            }
        ],
        [1.0],
        [_gradient_png()],
        60.0,
        6,
        None,
        3.0,
    )
    assert len(flashed) == 1
    assert "under the 3.0s floor" in flashed[0]
    assert "from 0.00s to 2.00s" in flashed[0]
    assert (
        render.variety_findings(
            [
                {
                    "kind": "diagram",
                    "visual": "svg:docs/assets/roles.svg",
                    "start": 0.0,
                    "end": 3.5,
                }
            ],
            [1.0],
            [_gradient_png()],
            60.0,
            6,
            None,
            3.0,
        )
        == []
    )


@pytest.mark.spec("US-EXPLAINER-VIDEO-R013")
def test_variety_gate_sees_thin_strokes() -> None:
    """T-024: block means keep thin glyph strokes out of the hash's blind spot."""
    render = _load_module("render_video")

    def stroke_png(x0: int) -> bytes:
        from PIL import Image

        image = Image.new("RGB", (512, 512), (255, 255, 255))
        for y in range(512):
            image.putpixel((x0, y), (0, 0, 0))
            image.putpixel((x0 + 1, y), (0, 0, 0))
        return _png_bytes(image)

    assert (
        render.hamming(render.dhash(stroke_png(24)), render.dhash(stroke_png(240)))
        >= render.DEFAULT_MIN_HASH_DISTANCE
    )


@pytest.mark.spec("US-EXPLAINER-VIDEO-R013")
def test_variety_gate_default_separates_distinct_stills() -> None:
    """T-023: the default distance passes distinct scenes, stalls on frozen ones."""
    render = _load_module("render_video")
    distinct = render.variety_findings(
        [],
        [1.0, 2.0],
        [_gradient_png(), _checker_png()],
        12.0,
        render.DEFAULT_MIN_HASH_DISTANCE,
    )
    assert distinct == []
    stalled = render.variety_findings(
        [],
        [1.0, 2.0],
        [_gradient_png(), _gradient_png()],
        12.0,
        render.DEFAULT_MIN_HASH_DISTANCE,
    )
    assert len(stalled) == 1
    assert "near-identical" in stalled[0]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R013")
def test_audit_record_gates_the_render(tmp_path: Path) -> None:
    """T-016: the full render refuses a missing or stale audit record."""
    render = _load_module("render_video")
    html = tmp_path / "scene.html"
    manifest = tmp_path / "manifest.json"
    html.write_text("<html></html>\n", encoding="utf-8")
    manifest.write_text("{}\n", encoding="utf-8")
    record_path = tmp_path / "audit.json"
    with pytest.raises(render.RenderError, match="no audit record"):
        render.load_audit_record(record_path, html, manifest)
    import hashlib

    record = {
        "gate": "passed",
        "html_sha256": hashlib.sha256(html.read_bytes()).hexdigest(),
        "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
    }
    render.write_audit_record(record_path, record)
    assert render.load_audit_record(record_path, html, manifest) == record
    html.write_text("<html>edited</html>\n", encoding="utf-8")
    with pytest.raises(render.RenderError, match="different scene page"):
        render.load_audit_record(record_path, html, manifest)
    html.write_text("<html></html>\n", encoding="utf-8")
    manifest.write_text('{"beats": []}\n', encoding="utf-8")
    with pytest.raises(render.RenderError, match="different manifest"):
        render.load_audit_record(record_path, html, manifest)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R013")
def test_audit_capture_runs_inside_one_event_loop(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """T-020: the audit capture awaits inside the caller's loop, never nests."""
    render = _load_module("render_video")
    import inspect

    assert inspect.iscoroutinefunction(render._capture_stills)
    monkeypatch.setitem(sys.modules, "playwright.async_api", None)
    with pytest.raises(render.RenderError, match="playwright is missing"):
        asyncio.run(
            render._capture_stills("http://127.0.0.1:1", "scene.html", [1.0],
                                   1920, 1080)
        )


@pytest.mark.spec("US-EXPLAINER-VIDEO-R014")
def test_capture_plan_is_ordered_and_capped() -> None:
    """T-017: frames round-robin over the pages and the job cap refuses."""
    render = _load_module("render_video")
    times = [0.0, 0.1, 0.2, 0.3, 0.4]
    plan = render.capture_plan(times, 2)
    assert [index for index, _ in plan[0]] == [0, 2, 4]
    assert [index for index, _ in plan[1]] == [1, 3]
    flat = [item for page in plan for item in page]
    assert sorted(flat, key=lambda item: item[0]) == list(enumerate(times))
    single = render.capture_plan(times, 1)
    assert len(single) == 1 and single[0] == [(i, t) for i, t in enumerate(times)]
    with pytest.raises(render.RenderError):
        render.capture_plan(times, 0)
    with pytest.raises(render.RenderError):
        render.capture_plan(times, 17)


def _fixture_tokens_package(tmp_path: Path) -> Path:
    """A fixture design-token package: one tokens.css with :root variables."""
    package = tmp_path / "arbora-design-tokens"
    package.mkdir()
    (package / "tokens.css").write_text(
        ":root {\n  --background: #e9ede5;\n  --foreground: #111111;\n"
        "  --primary: #04bd88;\n}\n",
        encoding="utf-8",
    )
    return package


@pytest.mark.spec("US-EXPLAINER-VIDEO-R011")
def test_repository_template_is_pure_and_token_driven(tmp_path: Path) -> None:
    """T-011: eight kinds, tokens from the manifest, no vendored token copy."""
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "window.renderAtTime" in text
    assert "window.__ASSETS_READY" in text
    kinds_block = text.split("const SCENE_KINDS = [", 1)[1].split("]", 1)[0]
    for kind in (
        "title",
        "diagram",
        "stat",
        "chain",
        "terminal",
        "quote",
        "endcard",
        "canopy",
    ):
        assert f'"{kind}"' in kinds_block
    # R039: the video is conceptual — the code kind is retired, not painted.
    assert '"code"' not in kinds_block
    # Colors and type arrive through manifest.tokens set on the root element.
    assert "manifest.tokens" in text
    assert "setProperty" in text
    # The skill vendors no copy of the design tokens.
    assert not list(SKILL_DIR.rglob("tokens.css"))
    assert not list(SKILL_DIR.rglob("tokens.json"))
    narrate = _load_module("narrate")
    tokens = narrate.design_tokens(_fixture_tokens_package(tmp_path))
    assert tokens == {
        "--background": "#e9ede5",
        "--foreground": "#111111",
        "--primary": "#04bd88",
    }
    empty = tmp_path / "empty-package"
    empty.mkdir()
    with pytest.raises(narrate.NarrateError, match="MISSING_TOKENS"):
        narrate.design_tokens(empty)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R011")
def test_design_tokens_read_the_root_theme_only(tmp_path: Path) -> None:
    """T-022: a dark theme override never leaks into the manifest tokens."""
    package = tmp_path / "pkg"
    package.mkdir()
    (package / "tokens.css").write_text(
        ":root {\n  --background: #e9ede5;\n  --card: #f7f8f2;\n}\n"
        ".dark {\n  --background: #121c17;\n  --card: #1c2a22;\n}\n",
        encoding="utf-8",
    )
    narrate = _load_module("narrate")
    assert narrate.design_tokens(package) == {
        "--background": "#e9ede5",
        "--card": "#f7f8f2",
    }


@pytest.mark.spec("US-EXPLAINER-VIDEO-R041")
def test_the_declared_token_face_paints_the_manifest(tmp_path: Path) -> None:
    """R041: the declared dark face merges over the :root base; the default
    stays the light face, so a repository declares the face it wears."""
    package = tmp_path / "pkg"
    package.mkdir()
    (package / "tokens.css").write_text(
        ":root {\n  --background: #e9ede5;\n  --card: #f7f8f2;\n}\n"
        ".dark {\n  --background: #121c17;\n  --card: #1c2a22;\n}\n",
        encoding="utf-8",
    )
    narrate = _load_module("narrate")
    assert narrate.design_tokens(package) == {
        "--background": "#e9ede5",
        "--card": "#f7f8f2",
    }
    assert narrate.design_tokens(package, "dark") == {
        "--background": "#121c17",
        "--card": "#1c2a22",
    }


@pytest.mark.spec("US-EXPLAINER-VIDEO-R042")
def test_the_subtitle_is_a_quiet_plain_line() -> None:
    """R042: one plain subtitle line, never per-word spans or a highlighted
    word mirroring the scene twice."""
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert ".word.active" not in text
    assert 'el("span", "word' not in text
    assert "caption.textContent = text;" in text
    assert "reserveCaptionSpace" in text
    # The pill carries the narration, so it paints the popover surface,
    # never the card color: the density gate (R054) must read the words
    # as information, not as bare page.
    assert ("background: var(--popover, #ffffff); "
            "border: 1px solid var(--border, #c5cfc1);") in text


@pytest.mark.spec("US-EXPLAINER-VIDEO-R043")
def test_a_visual_never_paints_two_acts() -> None:
    """R043: one visual owns one contiguous run of beats; a second run of the
    same visual refuses the build, and the template persists the scene."""
    build = _load_module("build_repo_video")
    one_run = {
        "beats": [
            {"scene": {"kind": "diagram", "data": {"svg": "<svg/>"}}},
            {"scene": {"kind": "diagram", "data": {"svg": "<svg/>"}}},
            {"scene": {"kind": "quote", "data": {"text": "x"}}},
        ]
    }
    assert build.visual_reuse_findings(one_run) == []
    two_runs = {
        "beats": [
            {"scene": {"kind": "diagram", "data": {"svg": "<svg/>"}}},
            {"scene": {"kind": "quote", "data": {"text": "x"}}},
            {"scene": {"kind": "diagram", "data": {"svg": "<svg/>"}}},
        ]
    }
    findings = build.visual_reuse_findings(two_runs)
    assert findings and "VISUAL_REUSED" in findings[0]
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert 'String(state.svgKey || "") === String(data.svg || "")' in text


@pytest.mark.spec("US-EXPLAINER-VIDEO-R011")
def test_repository_template_repaints_on_every_beat() -> None:
    """T-021: consecutive beats of one kind repaint from their own data."""
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    # The scene rebuild keys on the beat, not the kind: two terminal beats in
    # a row must not keep the first beat's window and output.
    assert "if (state.beat === beat && state.box) return;" in text
    assert "state.beat = beat;" in text
    assert "const state = { manifest: null, beat: null," in text


@pytest.mark.spec("US-EXPLAINER-VIDEO-R014")
def test_stalled_screenshot_is_retried_once() -> None:
    """T-025: a timed-out screenshot is retried once; other errors fail at once."""
    import asyncio

    render = _load_module("render_video")

    class Stalled:
        def __init__(self, stalls: int, error: type = TimeoutError) -> None:
            self.calls = 0
            self.stalls = stalls
            self.error = error

        async def evaluate(self, script: str, t: float) -> None:
            return None

        async def screenshot(self, type: str = "png") -> bytes:
            self.calls += 1
            if self.calls <= self.stalls:
                raise self.error("the renderer stalled")
            return b"png"

    page = Stalled(1)
    seen: list = []
    asyncio.run(
        render._capture_chunked(
            [page], [0.0, 1.0], 4, {}, lambda index, png: seen.append(index)
        )
    )
    assert page.calls == 3
    assert seen == [0, 1]
    broken = Stalled(1, ValueError)
    with pytest.raises(ValueError):
        asyncio.run(
            render._capture_chunked([broken], [0.0], 4, {}, lambda i, png: None)
        )
    assert broken.calls == 1


@pytest.mark.spec("US-EXPLAINER-VIDEO-R015")
def test_skill_documents_the_repository_recipe() -> None:
    """T-018: the skill teaches the repository video end to end."""
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    assert "## Repository videos" in text
    section = text.split("## Repository videos", 1)[1].split("\n## ", 1)[0]
    assert "--init --style repository" in section
    assert "--repo" in section
    assert "--usecases" in section
    assert "repo_scene.html" in section
    # The variety rule: visual cap, hash distance, mandatory audit record.
    assert "--max-visual-seconds" in section
    assert "--min-hash-distance" in section
    assert "audit.json" in section
    # A worked example anchors the recipe.
    assert "Worked example" in section


@pytest.mark.spec("US-EXPLAINER-VIDEO-R015")
def test_repository_eval_grades_scene_variety() -> None:
    """T-019: the repository-video eval grades scene variety from the sheet."""
    rows = [
        json.loads(line)
        for line in (SKILL_DIR / "evals" / "prompts.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    repo_rows = [row for row in rows if "repository" in row["id"]]
    assert len(repo_rows) == 1
    grader = repo_rows[0]["grader"]
    assert grader["kind"] == "audit_sheet"
    assert "scene_variety" in grader["checks"]
    assert grader["reads"] == "project/audit.json"
    assert "audit sheet" in repo_rows[0]["prompt"].lower()


@pytest.mark.spec("US-EXPLAINER-VIDEO-R016")
def test_leak_gate_refuses_a_planted_leak() -> None:
    """T-026: the audit refuses scene text that names the build host."""
    render = _load_module("render_video")
    clean_output = "Requirement already satisfied: demo in site-packages (1.0)"
    manifest = {
        "title": "Demo",
        "tagline": "a demo engine",
        "beats": [
            {
                "start": 0.0,
                "end": 2.0,
                "text": "start with one install",
                "scene": {
                    "kind": "terminal",
                    "data": {"command": "pip install demo", "output": [clean_output]},
                },
            },
            {
                "start": 2.0,
                "end": 4.0,
                "text": "the capture stays clean",
                "scene": {
                    "kind": "terminal",
                    "data": {"command": "resolve server", "output": [clean_output]},
                },
            },
        ],
    }
    clean_texts = ["start with one install pip install demo", "resolve server"]
    assert render.leak_findings(manifest, clean_texts) == []
    # The planted leak lives in the rendered frame text: the gate names the
    # frame, the rule and the string.
    findings = render.leak_findings(
        manifest,
        [
            clean_texts[0],
            "planted /var/tmp/lanes/demo/tmp/render-venv/lib/x/site-packages "
            "and ~dev/checkouts/demo and 10.1.2.3 and oc-validate",
        ],
    )
    joined = "\n".join(findings)
    assert "rendered frame 1" in joined
    assert "local-absolute-path" in joined
    assert "home-dir" in joined
    assert "private-address" in joined
    assert "internal-tool" in joined
    # A manifest whose own scene data leaks is refused by the manifest scan.
    planted_manifest = {
        "beats": [
            {
                "scene": {
                    "kind": "terminal",
                    "data": {"command": "echo", "output": ["~dev/checkouts/demo"]},
                }
            }
        ]
    }
    manifest_findings = render.leak_findings(planted_manifest, [])
    assert "scene 0 (terminal)" in manifest_findings[0]
    assert "home-dir" in manifest_findings[0]
    private = render.leak_findings({"beats": []}, ["a private host 192.168.4.7"])
    assert len(private) == 1
    assert "private-address" in private[0]
    # The audit wiring carries the leak scan into the refusal list.
    wired = render.audit_findings(
        manifest, [], [], [], [clean_texts[0], "planted /home/example/x"], [], 12.0, 10
    )
    assert any("rendered frame 1" in finding for finding in wired)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R017")
def test_layout_check_refuses_caption_overlap() -> None:
    """T-027: content never grows into the caption pill."""
    render = _load_module("render_video")
    caption = {"top": 876, "bottom": 1016, "left": 100, "right": 1800}
    over = {"desc": "div.code-line", "top": 800, "bottom": 940, "left": 120, "right": 1800}
    clear = {"desc": "div.code-line", "top": 700, "bottom": 840, "left": 120, "right": 1800}
    findings = render.layout_findings([{"caption": caption, "content": [over]}])
    assert findings
    assert "frame 0" in findings[0]
    assert "div.code-line" in findings[0]
    assert render.layout_findings([{"caption": caption, "content": [clear]}]) == []
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "reserveCaptionSpace" in text
    # The scene rebuild comes first: the reservation must paint the box the
    # frame actually carries, or a rebuilt box falls back to the CSS default.
    assert text.index("setKind(beat);") < text.index("reserveCaptionSpace();")
    # The probe measures the rect a viewer sees: an overflow-hidden ancestor
    # clips its descendants, so the diagram viewport never reads as content
    # growing under the caption.
    assert "overflow" in render.AUDIT_PROBE_JS
    assert "getBoundingClientRect" in render.AUDIT_PROBE_JS


@pytest.mark.spec("US-EXPLAINER-VIDEO-R018")
def test_chain_scene_reads_at_1080p() -> None:
    """T-028: edge labels under the line, MISSING dashed, hops in the lower frame."""
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    css = text.split("<style>", 1)[1].split("</style>", 1)[0]
    assert ".chain-join span {" in css
    assert "top: 14px" in css
    assert ".chain-join.missing {" in css
    assert "dashed" in css
    assert ".chain-panel {" in css
    assert "margin-top: auto" in css
    assert "chain-question" in css
    builder = text.split("function buildChain(data) {", 1)[1].split("function buildTerminal", 1)[0]
    assert "hop.contribution" in builder
    assert 'MISSING' in builder


@pytest.mark.spec("US-EXPLAINER-VIDEO-R019")
def test_diagram_fills_and_zooms_to_named_labels() -> None:
    """T-029: the diagram fills the safe area and zooms to the narrated part."""
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    css = text.split("<style>", 1)[1].split("</style>", 1)[0]
    assert "#diagram-svg { position: absolute; inset: 0; overflow: hidden; }" in css
    assert '#diagram-svg svg { width: 100%; height: 100%; display: block; }' in css
    builder = text.split("function buildDiagram(data) {", 1)[1].split("function buildCode", 1)[0]
    assert 'svg.setAttribute("width", "100%")' in builder
    assert "focusBox" in builder
    assert "Math.min(2.4" in builder
    assert "if (local && local.score > 0) return" in builder
    narrate = _load_module("narrate")
    svg = (
        "<svg><g><text class='t'>Connected data</text>"
        "<text class='t'>Graph · RDF · relational</text></g>"
        "<g><text class='t'>Durable store</text></g></svg>"
    )
    assert narrate.svg_focus_labels(
        svg, "Graph and RDF records live in one engine."
    ) == ["Graph · RDF · relational"]
    assert narrate.svg_focus_labels(svg, "nothing shared here") == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R020")
def test_code_excerpt_names_a_documented_symbol(tmp_path: Path) -> None:
    """T-030: the excerpt rule picks the documented symbol the narration names."""
    narrate = _load_module("narrate")
    repo = tmp_path / "repo"
    package = repo / "pkg"
    package.mkdir(parents=True)
    (package / "api.py").write_text(
        '"""The demo surface."""\n'
        "\n"
        "\n"
        "def _client() -> int:\n"
        '    """A private helper."""\n'
        "    return 1\n"
        "\n"
        "\n"
        "class Api:\n"
        '    """One method per provider operation."""\n'
        "\n"
        "\n"
        "def find_records(bbox: str) -> int:\n"
        '    """Search the vessel record by area, mark or name."""\n'
        "    return 2\n"
        "\n"
        "\n"
        "def find_stations(\n"
        "    self,\n"
        "    bbox: str | None = None,\n"
        "    limit: int = 20,\n"
        ") -> int:\n"
        '    """Search the tide stations by area, mark or name."""\n'
        "    return 3\n",
        encoding="utf-8",
    )
    (repo / "src").mkdir()
    (repo / "src" / "lib.rs").write_text(
        "/// A claim as stored and as read back.\n"
        "pub struct ClaimRecord {\n"
        "    pub claim_id: String,\n"
        "}\n",
        encoding="utf-8",
    )
    (repo / "docs").mkdir()
    (repo / "docs" / "query.md").write_text(
        "# Query\n\n```sql\nSELECT ?s WHERE { ?s ?p ?o }\nORDER BY ?s\n```\n",
        encoding="utf-8",
    )
    excerpt = narrate.select_code_excerpt(
        repo, "pkg/api.py", "Search the vessel record by area, mark or name."
    )
    assert excerpt["symbol"] == "find_records"
    assert excerpt["focus"] == 0
    assert excerpt["lines"][0].startswith("def find_records(")
    assert len(excerpt["lines"]) <= 18
    # A definition whose signature spans lines still opens its docstring:
    # the probe starts past the closing paren, not on the line after def.
    multiline = narrate.select_code_excerpt(
        repo, "pkg/api.py", "Search the tide stations by area, mark or name."
    )
    assert multiline["symbol"] == "find_stations"
    assert multiline["lines"][0].startswith("def find_stations(")
    rust = narrate.select_code_excerpt(repo, "src/lib.rs", "the claim as stored")
    assert rust["symbol"] == "ClaimRecord"
    assert rust["lines"][0].startswith("/// A claim as stored")
    markdown = narrate.select_code_excerpt(
        repo, "docs/query.md#L4-L6", "you query it with SQL."
    )
    assert markdown["language"] == "markdown"
    assert markdown["lines"] == ["SELECT ?s WHERE { ?s ?p ?o }", "ORDER BY ?s", "```"]
    with pytest.raises(narrate.NarrateError):
        narrate.select_code_excerpt(repo, "pkg/api.py", "the weather this week")


@pytest.mark.spec("US-EXPLAINER-VIDEO-R021")
def test_endcard_designs_its_links() -> None:
    """T-031: the end card is a composed card, not empty panels."""
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    css = text.split("<style>", 1)[1].split("</style>", 1)[0]
    assert ".end-wrap {" in css
    assert ".end-repo {" in css
    assert ".end-purpose {" in css
    assert ".end-links {" in css
    assert ".end-link svg {" in css
    assert ".end-card" not in css
    builder = text.split("function buildEndcard(data) {", 1)[1].split("const BUILDERS", 1)[0]
    assert "data.repo" in builder
    assert "data.purpose" in builder
    assert "END_ICONS" in builder


@pytest.mark.spec("US-EXPLAINER-VIDEO-R022")
def test_claim_findings_check_every_screen_number(tmp_path: Path) -> None:
    """T-032: every on-screen number is the repository's own at render time."""
    narrate = _load_module("narrate")
    repo = tmp_path / "repo"
    family = repo / "specs" / "family-a"
    family.mkdir(parents=True)
    (family / "requirements.md").write_text(
        "# Family A\n\n| ID | Requirement | Acceptance |\n|---|---|---|\n"
        "| `DEMO-A-R001` | row | ok |\n| `DEMO-A-R002` | row | ok |\n"
        "| `DEMO-A-R003` | row | ok |\n",
        encoding="utf-8",
    )
    (repo / "connector_contracts.py").write_text(
        'TOOLS = [\n    tools=("demo_one",),\n    tools=("demo_two", "demo_three"),\n]\n',
        encoding="utf-8",
    )
    grounded = {
        "beats": [
            {
                "text": "The tree holds three rows.",
                "scene": {
                    "kind": "stat",
                    "data": {
                        "stats": [
                            {"label": "spec rows", "value": 3},
                            {"label": "family-a", "value": 3},
                            {"label": "read-only tools", "value": 3},
                        ]
                    },
                },
            },
            {
                "text": "Three read-only tools: one, two and three.",
                "scene": {"kind": "quote", "data": {"text": "x"}},
            },
        ]
    }
    assert narrate.video_claim_findings(repo, grounded) == []
    # A compound spoken count reads as its own number, not its base word.
    assert narrate.claim_number("Twenty-one") == 21
    assert narrate.claim_number("twenty two") == 22
    assert narrate.claim_number("three") == 3
    stale = {
        "beats": [
            {
                "text": "The tree holds nine rows.",
                "scene": {
                    "kind": "stat",
                    "data": {
                        "stats": [
                            {"label": "spec rows", "value": 9},
                            {"label": "family-a", "value": 3},
                        ]
                    },
                },
            },
            {
                "text": "Twenty-two read-only tools: the demo surface.",
                "scene": {"kind": "quote", "data": {"text": "x"}},
            },
        ]
    }
    findings = narrate.video_claim_findings(repo, stale)
    joined = "\n".join(findings)
    assert "scene 0 (stat)" in joined
    assert "scene 1 (quote)" in joined
    assert "connector contract declares 3" in joined


@pytest.mark.spec("US-EXPLAINER-VIDEO-R023")
def test_repository_eval_grades_leak_and_caption() -> None:
    """T-033: the graded eval covers the leak and caption gates."""
    rows = [
        json.loads(line)
        for line in (SKILL_DIR / "evals" / "prompts.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    repo_rows = [row for row in rows if "repository" in row["id"]]
    assert len(repo_rows) == 1
    checks = repo_rows[0]["grader"]["checks"]
    for check in ("scene_variety", "leak_free", "caption_safe"):
        assert check in checks
    spec = yaml.safe_load(
        (SKILL_DIR / "skill.spec.yml").read_text(encoding="utf-8")
    )
    evals = [row for row in spec["evals"] if "repository" in row["id"]]
    assert evals[0]["grader"]["checks"] == checks
    skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    section = skill_text.split("## Repository videos", 1)[1]
    assert "Leak-free scene text" in section
    assert "Caption safe area" in section


def _fixture_chains(tmp_path: Path) -> Path:
    """A catalogue fixture over the chain rule: one question per branch."""
    path = tmp_path / "chains.md"
    rows = [
        # (question, hops as (node, join), qualifies?)
        ("UC-Q1", [("demo-engine", "EXISTS"), ("demo-store", "MISSING · gap:x"),
                   ("demo-api", "EXISTS"), ("demo-ui", "EXISTS"),
                   ("demo-cli", "EXISTS"), ("demo-end", "EXISTS")]),
        ("UC-Q2", [("demo-engine", "EXISTS"), ("demo-store", "EXISTS"),
                   ("demo-api", "EXISTS"), ("demo-ui", "EXISTS"),
                   ("demo-cli", "EXISTS"), ("demo-end", "EXISTS"),
                   ("demo-extra", "EXISTS"), ("demo-more", "EXISTS")]),
        ("UC-Q3", [("demo-engine", "INFERRABLE"), ("demo-store", "INFERRABLE"),
                   ("demo-api", "EXISTS"), ("demo-ui", "EXISTS"),
                   ("demo-cli", "EXISTS"), ("demo-end", "EXISTS"),
                   ("demo-extra", "EXISTS"), ("demo-more", "EXISTS"),
                   ("demo-last", "EXISTS"), ("demo-final", "EXISTS")]),
        ("UC-Q4", [("alpha-store", "EXISTS"), ("beta-api", "EXISTS"),
                   ("gamma-ui", "EXISTS"), ("delta-cli", "EXISTS"),
                   ("epsilon-end", "EXISTS"), ("zeta-extra", "EXISTS"),
                   ("demo-engine", "EXISTS")]),
        ("UC-Q5", [("demo-engine", "EXISTS"), ("demo-store", "EXISTS"),
                   ("demo-api", "EXISTS"), ("demo-ui", "EXISTS"),
                   ("demo-cli", "EXISTS"), ("demo-end", "EXISTS"),
                   ("demo-extra", "EXISTS"), ("demo-more", "EXISTS"),
                   ("demo-last", "EXISTS")]),
    ]
    blocks = ["# Questions\n"]
    for question, hops in rows:
        table = [
            "## %s — Fixture walk\n" % question,
            "### Hop chain\n",
            "| # | Node | Class | What | Join |",
            "|---|---|---|---|---|",
        ]
        for index, (node, join) in enumerate(hops, start=1):
            table.append("| %d | `%s` | Widget | hop %d | %s |" % (index, node, index, join))
        blocks.append("\n".join(table) + "\n")
    path.write_text("\n".join(blocks), encoding="utf-8")
    return path


@pytest.mark.spec("US-EXPLAINER-VIDEO-R024")
def test_diagram_window_cuts_between_elements() -> None:
    """T-034: the zoom window cuts between elements, never through one."""
    render = _load_module("render_video")
    holder = {"top": 90, "bottom": 870, "left": 120, "right": 1800}
    straddling = {"desc": "g.card", "top": 300, "bottom": 500,
                 "left": 1700, "right": 1900}
    inside = {"desc": "g.card", "top": 200, "bottom": 400,
              "left": 200, "right": 600}
    outside = {"desc": "g.card", "top": 300, "bottom": 500,
               "left": 1810, "right": 1900}
    findings = render.diagram_findings(
        [{"caption": {"top": 900, "bottom": 1000, "left": 180, "right": 1740},
          "content": [], "diagram": {"holder": holder, "elements": [straddling]}}]
    )
    assert findings
    assert "frame 0" in findings[0]
    assert "g.card" in findings[0]
    assert "cuts through" in findings[0]
    for element in (inside, outside):
        assert render.diagram_findings(
            [{"caption": {"top": 900, "bottom": 1000, "left": 180, "right": 1740},
              "content": [], "diagram": {"holder": holder, "elements": [element]}}]
        ) == []
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    builder = text.split("function buildDiagram(data) {", 1)[1].split("function buildCode", 1)[0]
    assert "function elementBoxes" in builder
    assert "function cutCount" in builder
    assert "function cutSafeTarget" in builder
    # The window search walks the zooms down until nothing is cut, so a wide
    # narrated part pans the window instead of being cropped through.
    assert "z *= 0.85" in builder
    assert builder.index("elementBoxes(holderRect)") < builder.index(
        "svg.style.transform ="
    )
    assert "diagram" in render.AUDIT_PROBE_JS


@pytest.mark.spec("US-EXPLAINER-VIDEO-R025")
def test_source_label_keeps_a_reserved_corner() -> None:
    """T-035: the source label intersects nothing and keeps its corner."""
    render = _load_module("render_video")
    caption = {"top": 900, "bottom": 1000, "left": 180, "right": 1740}
    label = {"desc": "div.diagram-source", "source": True, "top": 24,
             "bottom": 74, "left": 120, "right": 700}
    over = {"desc": "div.code-line", "source": False, "top": 60,
            "bottom": 120, "left": 120, "right": 700}
    clear = {"desc": "div.code-line", "source": False, "top": 200,
             "bottom": 260, "left": 120, "right": 700}
    findings = render.diagram_findings(
        [{"caption": caption, "content": [label, over], "diagram": None}]
    )
    assert findings
    assert "source label intersects" in findings[0]
    assert "div.code-line" in findings[0]
    assert render.diagram_findings(
        [{"caption": caption, "content": [label, clear], "diagram": None}]
    ) == []
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    css = text.split("<style>", 1)[1].split("</style>", 1)[0]
    assert ".diagram-source {" in css
    assert "top: -66px" in css
    builder = text.split("function buildDiagram(data) {", 1)[1].split("function buildCode", 1)[0]
    assert 'el("div", "diagram-source")' in builder


def _fixture_chain_manifest(repo: str, hops: list[dict]) -> dict:
    return {
        "repo": repo,
        "beats": [
            {"scene": {"kind": "chain", "data": {"question": "UC-Q1", "hops": hops}}},
        ],
    }


@pytest.mark.spec("US-EXPLAINER-VIDEO-R026")
def test_chain_selection_shows_only_joinable_chains(tmp_path: Path) -> None:
    """T-036: chains are selected by the joinable-window rule, gaps dropped."""
    driver = _load_module("build_repo_video")
    render = _load_module("render_video")
    catalogue = _fixture_chains(tmp_path)
    selected = driver.select_chains(catalogue, "demo")
    assert [chain["question"] for chain in selected] == ["UC-Q5", "UC-Q2"]
    assert all(len(chain["hops"]) <= driver.CHAIN_CAP for chain in selected)
    assert selected[0]["hops"][0]["node"] == "demo-engine"
    # A window is joinable when the repository is in it and no painted join
    # is missing, with at most one inferrable hop.
    chain = {"hops": [{"node": "demo-a", "join": "EXISTS"}]}
    assert driver.chain_window_ok({**chain, "hops": [
        {"node": "demo-a", "join": "EXISTS"},
        {"node": "demo-b", "join": "INFERRABLE"},
        {"node": "demo-c", "join": "EXISTS"},
    ]}, "demo")
    assert not driver.chain_window_ok({"hops": [
        {"node": "demo-a", "join": "EXISTS"},
        {"node": "demo-b", "join": "MISSING"},
    ]}, "demo")
    assert not driver.chain_window_ok({"hops": [
        {"node": "demo-a", "join": "INFERRABLE"},
        {"node": "demo-b", "join": "INFERRABLE"},
    ]}, "demo")
    # A window without the repository in its own namespace does not qualify.
    assert not driver.chain_window_ok({"hops": [
        {"node": "widget-a", "join": "EXISTS"},
    ]}, "demo")
    # The repository's own namespace counts as the repository itself.
    assert driver.chain_window_ok({"hops": [
        {"node": "widget-a", "join": "EXISTS"},
        {"node": "demo-finance", "join": "EXISTS"},
    ]}, "demo")
    # The audit re-checks the painted manifest.
    clean = _fixture_chain_manifest("demo", [
        {"node": "demo-a", "join": "EXISTS"},
        {"node": "demo-b", "join": "INFERRABLE"},
    ])
    assert render.chain_findings(clean) == []
    gapped = _fixture_chain_manifest("demo", [
        {"node": "demo-a", "join": "EXISTS"},
        {"node": "demo-b", "join": "MISSING"},
    ])
    findings = render.chain_findings(gapped)
    assert findings
    assert "MISSING" in findings[0]
    foreign = _fixture_chain_manifest("demo", [
        {"node": "other-mcp", "join": "EXISTS"},
    ])
    assert render.chain_findings(foreign)
    assert any("demo as a hop" in finding for finding in render.chain_findings(foreign))
    too_many = _fixture_chain_manifest("demo", [
        {"node": "demo-a", "join": "EXISTS"} for _ in range(7)
    ])
    assert render.chain_findings(too_many)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R027")
def test_terminal_scene_shows_a_fresh_install(tmp_path: Path, monkeypatch) -> None:
    """T-037: a real install from a fresh environment, trimmed and masked."""
    driver = _load_module("build_repo_video")
    lines = [
        "Processing /staged/wheelhouse/demo-1.2.3-py3-none-any.whl",
        "Installing collected packages: demo",
        "  Attempting uninstall: demo",
        "Successfully installed demo-1.2.3",
    ]
    trimmed = driver.trim_install_output(lines)
    assert trimmed[0].startswith("Processing")
    assert trimmed[-1] == "Successfully installed demo-1.2.3"
    assert len(trimmed) == 4
    short = driver.trim_install_output(["Successfully installed demo-1.0"])
    assert short == ["Successfully installed demo-1.0"]
    calls: list[list[str]] = []

    class FakeResult:
        returncode = 0
        stdout = "\n".join(lines)
        stderr = ""

    def fake_run(command, capture_output=True, text=True, timeout=None, cwd=None):
        calls.append(list(command))
        return FakeResult()

    monkeypatch.setattr(driver.subprocess, "run", fake_run)
    work = tmp_path
    wheel = work / "wheelhouse"
    out = driver.install_capture(["demo"], wheel, work, 3, sys.executable)
    assert out[-1] == "Successfully installed demo-1.2.3"
    assert calls[0][1:3] == ["-m", "venv"]
    assert str(wheel) in calls[1]
    assert "--no-index" in calls[1]
    assert "--find-links" in calls[1]
    assert calls[1][-1] == "demo"
    assert calls[1][1] == "install"
    # A plain command keeps its capture but every host path run is masked.
    monkeypatch.setattr(
        driver.subprocess, "run",
        lambda command, capture_output=True, text=True, timeout=None, cwd=None: type(
            "R", (), {"returncode": 0, "stdout": "at /var/tmp/secret/thing/x.py", "stderr": ""}
        )(),
    )
    data = driver.terminal_data(
        "python -c \"print(1)\"", Path(sys.executable).parent, wheel, work, 1,
        lambda text: text.replace("/var/tmp/secret/thing/x.py", "x.py"),
    )
    assert data["output"] == ["at x.py"]
    assert data["command"] == "python -c \"print(1)\""


@pytest.mark.spec("US-EXPLAINER-VIDEO-R052")
def test_the_success_line_caps_at_the_installed_targets() -> None:
    """T-061: a wide closure's resolved-version line stays inside the
    ceiling, keeping the installed target's own version on screen."""
    driver = _load_module("build_repo_video")
    closure = [f"pkg{i:02d}-1.0.0" for i in range(92)]
    line = "Successfully installed arbora-0.1.11 " + " ".join(closure)
    capped = driver.cap_success_line(line, ["arbora"])
    assert len(capped.split()) <= driver.BLOCK_WORD_CAP
    assert "arbora-0.1.11" in capped
    assert "and 92 more packages" in capped
    assert "pkg00" not in capped
    # A line inside the ceiling passes through untouched; with no target
    # named the frame keeps the list head plus the count.
    assert (
        driver.cap_success_line("Successfully installed demo-1.2.3", None)
        == "Successfully installed demo-1.2.3"
    )
    fallback = driver.cap_success_line(line, None)
    assert len(fallback.split()) <= driver.BLOCK_WORD_CAP
    assert "pkg00-1.0.0" in fallback
    assert "and 75 more packages" in fallback


@pytest.mark.spec("US-EXPLAINER-VIDEO-R028")
def test_build_driver_gates_claims_and_records_measurements(
    tmp_path: Path, monkeypatch
) -> None:
    """T-038: the manifest assembles and stale claims refuse the build."""
    from types import SimpleNamespace

    driver = _load_module("build_repo_video")
    repo = _fixture_repo(tmp_path)
    catalogue = _fixture_chains(tmp_path)
    beats = {
        "duration": 10.0,
        "sentences": [
            {"start": 0.0, "end": 4.0, "text": "One chain.", "beat": "connect",
             "scene": {"kind": "chain", "ref": "catalogue:UC-Q9"}},
            {"start": 4.0, "end": 8.0, "text": "Install it.", "beat": "start",
             "scene": {"kind": "terminal", "ref": "pip install demo-engine"}},
            {"start": 8.0, "end": 10.0, "text": "Three rows.", "beat": "use",
             "scene": {"kind": "stat", "ref": "specs"}},
        ],
    }
    narrate = SimpleNamespace(
        repo_readme_lead=lambda path: "Demo engine is a small example engine.",
        repo_spec_counts=lambda path: {
            "families": [{"family": "family-a", "rows": 3}], "total_rows": 3,
        },
        redact_local_paths=lambda text: text,
        video_claim_findings=lambda path, manifest: [],
    )
    def fake_install(packages, wheel, work, index, exe):
        # The build stages every install through the wheelhouse and work
        # directory it names, one fresh environment per install scene.
        assert packages == ["demo-engine"]
        assert str(wheel) == str(tmp_path / "wh")
        assert str(work) == str(tmp_path)
        assert index == 1
        assert Path(exe) == Path(sys.executable)
        return ["Successfully installed demo-engine-0.1.0"]

    monkeypatch.setattr(driver, "install_capture", fake_install)
    manifest, dropped = driver.build_manifest(
        repo, {"topic": "Demo"}, beats, narrate, {}, catalogue,
        tmp_path / "wh", tmp_path, "demo",
    )
    assert manifest["repo"] == "demo"
    assert manifest["duration"] == 11.0
    chain = manifest["beats"][0]["scene"]
    assert chain["kind"] == "chain"
    assert chain["data"]["question"] == "UC-Q5"
    assert len(chain["data"]["hops"]) <= driver.CHAIN_CAP
    terminal = manifest["beats"][1]["scene"]
    assert terminal["kind"] == "terminal"
    assert terminal["data"]["command"] == "pip install demo-engine"
    stat = manifest["beats"][2]["scene"]
    assert stat["data"]["stats"][0]["value"] == 3
    assert dropped == []
    # A catalogue with no qualifying chain drops the chain scene.
    empty = tmp_path / "empty.md"
    empty.write_text("# Questions\n", encoding="utf-8")
    manifest, dropped = driver.build_manifest(
        repo, {"topic": "Demo"}, beats, narrate, {}, empty,
        tmp_path / "wh", tmp_path, "demo",
    )
    assert manifest["beats"][0]["scene"]["kind"] == "quote"
    assert dropped == ["catalogue:UC-Q9"]
    # Stale claims refuse the build before the audit.
    narrate.video_claim_findings = lambda path, manifest: [
        "scene 2 (stat): spec rows on screen 3 but the spec tree holds 4"
    ]
    with pytest.raises(driver.BuildError):
        driver.gate_claims(repo, manifest, narrate)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R029")
def test_local_engine_seam_resolves_the_installed_class() -> None:
    """T-039: the local seam runs whichever engine class is published."""
    from types import SimpleNamespace

    narrate = _load_module("narrate")
    published = SimpleNamespace(Kokoro=object())
    assert narrate.engine_class(published) is published.Kokoro
    both = SimpleNamespace(KokoroOnnx=object(), Kokoro=object())
    assert narrate.engine_class(both) is both.KokoroOnnx
    with pytest.raises(narrate.NarrateError):
        narrate.engine_class(object())


@pytest.mark.spec("US-EXPLAINER-VIDEO-R030")
def test_repository_eval_grades_cut_and_chain() -> None:
    """T-040: the graded eval covers the cut rule and the chain rule."""
    rows = [
        json.loads(line)
        for line in (SKILL_DIR / "evals" / "prompts.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
        if line.strip()
    ]
    repo_rows = [row for row in rows if "repository" in row["id"]]
    assert len(repo_rows) == 1
    checks = repo_rows[0]["grader"]["checks"]
    for check in ("scene_variety", "leak_free", "caption_safe",
                  "diagram_cut_safe", "chain_hops_join"):
        assert check in checks
    spec = yaml.safe_load(
        (SKILL_DIR / "skill.spec.yml").read_text(encoding="utf-8")
    )
    evals = [row for row in spec["evals"] if "repository" in row["id"]]
    assert evals[0]["grader"]["checks"] == checks
    skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    section = skill_text.split("## Repository videos", 1)[1]
    assert "Diagram cut rule" in section
    assert "Chain join rule" in section
    render = _load_module("render_video")
    source = (SCRIPTS / "render_video.py").read_text(encoding="utf-8")
    assert '"diagram_cut_check"' in source
    assert '"chain_check"' in source


@pytest.mark.spec("US-EXPLAINER-VIDEO-R031")
def test_terminal_command_runs_in_the_fresh_env_and_refuses_errors(
    tmp_path: Path, monkeypatch
) -> None:
    """T-041: a non-install command runs where the package is installed.

    With a fresh environment the build names, the command's interpreter is
    the fresh one, so a command importing the installed package shows its
    real result; a capture carrying a traceback refuses the build instead
    of painting an error.
    """
    driver = _load_module("build_repo_video")
    calls: list[list[str]] = []

    class Ok:
        returncode = 0
        stdout = "server binary at /opt/medulla/server\n"
        stderr = ""

    def fake_run(command, capture_output=True, text=True, timeout=None, cwd=None):
        calls.append(list(command))
        return Ok()

    monkeypatch.setattr(driver.subprocess, "run", fake_run)
    work = tmp_path
    wheel = work / "wheelhouse"
    wheel.mkdir()
    fresh = work / "fresh-env-01"
    fresh.mkdir()
    fake_python = fresh / "python"
    fake_python.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    fake_python.chmod(0o755)
    data = driver.terminal_data(
        "python -c \"print(1)\"", Path(sys.executable).parent, wheel, work, 1,
        lambda text: text, fresh,
    )
    assert calls[0][0] == str(fake_python)
    assert data["output"] == ["server binary at /opt/medulla/server"]
    # Without a fresh environment the build interpreter is the fallback.
    calls.clear()
    driver.terminal_data(
        "python -c \"print(1)\"", Path(sys.executable).parent, wheel, work, 1,
        lambda text: text, None,
    )
    assert calls[0][0] == str(Path(sys.executable).parent / "python")

    class Bad:
        returncode = 0
        stdout = "Traceback (most recent call last):\n  File \"<string>\", line 1\nModuleNotFoundError: No module named 'medulla'\n"
        stderr = ""

    monkeypatch.setattr(driver.subprocess, "run", lambda *a, **k: Bad())
    with pytest.raises(driver.BuildError) as raised:
        driver.terminal_data(
            "python -c \"import medulla\"", Path(sys.executable).parent, wheel,
            work, 1, lambda text: text, fresh,
        )
    assert "traceback" in str(raised.value).lower() or "error" in str(raised.value).lower()


@pytest.mark.spec("US-EXPLAINER-VIDEO-R032")
def test_chain_row_fits_the_frame_and_the_audit_refuses_a_cut() -> None:
    """T-042: the hop row fits the scene box and the audit refuses a cut."""
    driver = _load_module("render_video")
    template = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "row.style.width = need" in template
    assert "transformOrigin" in template
    assert ".chain-node" in driver.AUDIT_PROBE_JS
    stage = {"top": 0, "bottom": 1080, "left": 0, "right": 1920}
    clean = [{"chain": {"stage": stage, "nodes": [
        {"top": 100, "bottom": 200, "left": 120, "right": 400},
    ]}}]
    assert driver.chain_frame_findings(clean) == []
    cut = [{"chain": {"stage": stage, "nodes": [
        {"top": 100, "bottom": 200, "left": 1700, "right": 2100},
    ]}}]
    findings = driver.chain_frame_findings(cut)
    assert findings
    assert "outside the frame" in findings[0]
    # A frame without a chain scene is not judged.
    assert driver.chain_frame_findings([{"chain": None}]) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R033")
def test_committed_palette_binds_into_the_render(tmp_path: Path) -> None:
    """T-043: the committed scene palette paints the video."""
    driver = _load_module("build_repo_video")
    repo = _fixture_repo(tmp_path)
    (repo / "docs" / "video").mkdir(parents=True)
    (repo / "docs" / "video" / "scene.json").write_text(
        json.dumps({
            "title": "Demo",
            "palette": {"bg1": "#0b1026", "bg2": "#1b2a6b", "accent": "#ffd166",
                        "subject": "#ff9f43", "text": "#f5f7ff"},
            "tagline": "The `demo-engine` distribution **provides** Demo.",
        }),
        encoding="utf-8",
    )
    beats = {"duration": 4.0, "sentences": [
        {"start": 0.0, "end": 4.0, "text": "One line.", "beat": "hook",
         "scene": {"kind": "title", "ref": "repo"}},
    ]}
    narrate = _load_module("narrate")
    manifest, _ = driver.build_manifest(
        repo, {"topic": "Demo"}, beats, narrate, {}, None,
        tmp_path / "wh", tmp_path, "demo",
    )
    assert manifest["palette"]["bg1"] == "#0b1026"
    assert manifest["tagline"] == "The demo-engine distribution provides Demo."
    template = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "manifest.palette" in template
    assert "color-mix" in template


@pytest.mark.spec("US-EXPLAINER-VIDEO-R034")
def test_markdown_and_error_text_refuses_the_sheet() -> None:
    """T-044: markdown artifacts and error strings refuse the sheet."""
    render = _load_module("render_video")
    driver = _load_module("build_repo_video")
    assert driver.strip_markdown(
        "The `medulla` distribution **provides** Medulla; [docs](https://x/y) here."
    ) == "The medulla distribution provides Medulla; docs here."
    manifest = {
        "title": "Medulla",
        "tagline": "The `medulla` distribution provides Medulla.",
        "beats": [
            {"scene": {"kind": "quote", "data": {"text": "clean line"}}},
            {"scene": {"kind": "terminal", "data": {
                "command": "python -c", "output": [
                    "Traceback (most recent call last):",
                    "ModuleNotFoundError: No module named 'medulla'",
                ]}}},
            {"scene": {"kind": "code", "data": {"lines": ["`quoted` in code"]}}},
        ],
    }
    findings = render.text_findings(manifest, ["frame text with a traceback:\nModuleNotFoundError: x"])
    assert any("inline-code" in finding for finding in findings)
    assert any("traceback" in finding for finding in findings)
    assert any("exception" in finding for finding in findings)
    # A code scene keeps its source: no markdown refusal for its lines, but
    # an error it carries still refuses.
    code_only = {
        "title": "T", "tagline": "t",
        "beats": [{"scene": {"kind": "code", "data": {"lines": ["`x`", "**y**"]}}}],
    }
    code_findings = render.text_findings(code_only, [])
    assert code_findings == []
    assert render.text_findings({"title": "T", "tagline": "t", "beats": []}, []) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R035")
def test_a_declared_chain_ref_paints_its_own_chain(tmp_path: Path) -> None:
    """T-045: a qualifying declared chain is never replaced by a longer one."""
    driver = _load_module("build_repo_video")
    catalogue = _fixture_chains(tmp_path)
    beats = {"duration": 8.0, "sentences": [
        {"start": 0.0, "end": 4.0, "text": "One.", "beat": "connect",
         "scene": {"kind": "chain", "ref": "catalogue:UC-Q5"}},
        {"start": 4.0, "end": 8.0, "text": "Two.", "beat": "connect",
         "scene": {"kind": "chain", "ref": "catalogue:UC-Q1"}},
    ]}
    narrate = SimpleNamespace(
        repo_readme_lead=lambda path: "Demo engine.",
        repo_spec_counts=lambda path: {"families": [], "total_rows": 0},
        redact_local_paths=lambda text: text,
        video_claim_findings=lambda path, manifest: [],
    )
    manifest, dropped = driver.build_manifest(
        _fixture_repo(tmp_path), {"topic": "Demo"}, beats, narrate, {},
        catalogue, tmp_path / "wh", tmp_path, "demo",
    )
    assert manifest["beats"][0]["scene"]["data"]["question"] == "UC-Q5"
    # UC-Q1 carries a missing join, so it does not qualify: the fallback
    # paints the longest remaining qualifying chain and names the swap.
    assert manifest["beats"][1]["scene"]["data"]["question"] == "UC-Q2"
    assert manifest["chain_substitutions"] == [
        {"declared": "UC-Q1", "painted": "UC-Q2"}
    ]
    assert dropped == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R036")
def test_the_mix_normalizes_to_the_delivery_loudness(tmp_path: Path) -> None:
    """T-046: the master lands at a delivery loudness, not dead quiet."""
    mixer = _load_module("mix_audio")
    vo = tmp_path / "vo.wav"
    rate = 24000
    with wave.open(str(vo), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        frames = bytearray()
        for index in range(rate * 3):
            tone = math.sin(2.0 * math.pi * 220.0 * index / rate)
            frames += int(tone * 9000).to_bytes(2, "little", signed=True)
        handle.writeframes(bytes(frames))
    beats_path = tmp_path / "beats.json"
    beats_path.write_text(
        json.dumps({"duration": 3.0, "sentences": [
            {"start": 0.0, "end": 3.0, "text": "One line."}
        ]}),
        encoding="utf-8",
    )
    out = tmp_path / "mix.wav"
    assert mixer.main(["--vo", str(vo), "--beats", str(beats_path),
                       "--out", str(out)]) == 0
    measured = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(out), "-af", "ebur128", "-f",
         "null", "-"],
        capture_output=True, text=True,
    )
    tail = measured.stderr.split("Integrated loudness:")[-1]
    loudness = float(tail.split()[1])
    assert -19.0 <= loudness <= -13.0
    # An out-of-range target refuses by name.
    assert mixer.main(["--vo", str(vo), "--beats", str(beats_path),
                       "--out", str(out), "--target-lufs", "0"]) == 1


@pytest.mark.spec("US-EXPLAINER-VIDEO-R021")
def test_the_driver_composes_the_endcard(tmp_path: Path) -> None:
    """T-047: the end card carries purpose and distinct icon links."""
    driver = _load_module("build_repo_video")
    narrate = _load_module("narrate")
    data = driver.resolve_scene(
        "endcard", "links", {"text": "closing"}, _fixture_repo(tmp_path),
        narrate, tmp_path / "wh", tmp_path, "demo", 0,
        tagline="Demo engine is a small example engine.",
    )
    assert data["repo"] == "demo"
    assert data["purpose"] == "Demo engine is a small example engine."
    icons = {link["icon"] for link in data["links"]}
    assert {"github", "pages", "org"} <= icons
    assert len(data["links"]) == 4


@pytest.mark.spec("US-EXPLAINER-VIDEO-R019")
def test_the_driver_wires_the_diagram_zoom(tmp_path: Path) -> None:
    """T-048: the diagram scene zooms to the labels the narration names."""
    driver = _load_module("build_repo_video")
    narrate = _load_module("narrate")
    repo = tmp_path / "demo-engine"
    (repo / "docs" / "assets").mkdir(parents=True)
    (repo / "docs" / "assets" / "demo.svg").write_text(
        "<svg><g><text>Graph · RDF · relational</text></g>"
        "<g><text>Nothing here</text></g></svg>",
        encoding="utf-8",
    )
    beat = {"text": "Graph and RDF records live in one engine."}
    data = driver.resolve_scene(
        "diagram", "docs/assets/demo.svg", beat, repo,
        narrate, tmp_path / "wh", tmp_path, "demo", 0,
    )
    assert data["focus"] == ["Graph · RDF · relational"]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R034")
def test_the_canopy_card_carries_plain_reading_text(tmp_path: Path) -> None:
    """T-049: the canopy card's description is stripped of markdown marks."""
    driver = _load_module("build_repo_video")
    narrate = _load_module("narrate")
    repo = tmp_path / "demo-engine"
    repo.mkdir()
    (repo / "README.md").write_text(
        "# Demo Engine\n\n"
        "The `demo-engine` distribution **provides** Demo; import it as `demo`.\n",
        encoding="utf-8",
    )
    (repo / "specs" / "family-a").mkdir(parents=True)
    (repo / "specs" / "family-a" / "requirements.md").write_text(
        "# rows\n\n| ID | Requirement | Acceptance |\n|---|---|---|\n"
        "| `DEMO-R001` | one | two |\n",
        encoding="utf-8",
    )
    data = driver.resolve_scene(
        "canopy", "canopy:demo", {"text": "x"}, repo,
        narrate, tmp_path / "wh", tmp_path, "demo", 0,
    )
    description = data["card"]["description"]
    assert description == "The demo-engine distribution provides Demo; import it as demo."


@pytest.mark.spec("US-EXPLAINER-VIDEO-R037")
def test_the_voice_speaks_the_name_as_the_authors_pronounce_it() -> None:
    """T-050: the phoneme map corrects the spoken name; spelling never changes."""
    narrate = _load_module("narrate")
    # The map turns the phonemizer's meh-DUL-luh into meh-DOO-luh.
    assert (
        narrate.apply_pronunciation("hello mˈɛdʌlə world")
        == "hello mɛdˈuːlə world"
    )
    # Unmapped phonemes pass through untouched.
    assert narrate.apply_pronunciation("ˈheloʊ wˈɜːld") == "ˈheloʊ wˈɜːld"
    # The map keeps the verb's living sound where the phonemizer says the
    # noun's (R037): "lives" is spoken LIVZ, never LYVZ.
    assert narrate.apply_pronunciation("memory lˈaɪvz here") == "memory lˈɪvz here"
    # The fleet names the authors pronounce: Axil as the axle, Tuig as the
    # twig, Arbora stressed on its middle syllable (both the plain and the
    # r-coloured closing), Meristem with its clear closing stem.
    assert (
        narrate.apply_pronunciation(
            "ˈæksɪl tˈuːɪɡ ˈɑːɹbɔːɹə ˈɑːɹbɔːɹɚ mˈɛɹɪstəm"
        )
        == "ˈæksəl tˈwɪɡ ˌɑːɹbˈɔːɹə ˌɑːɹbˈɔːɹə mˈɛɹɪstɛm"
    )
    # The review names the fixes: knuckles lands the authors' hearing,
    # provenance as PRAH-vuh-nuns, dedup as DEE-DOOP.
    assert narrate.apply_pronunciation("nˈʌkəlz") == "ˈnʌkəlz"
    assert narrate.apply_pronunciation("pɹˈuːvnəns") == "pɹˈɑːvnəns"
    assert narrate.apply_pronunciation("dᵻdˈʌp") == "ˈdiːduːp"
    # Scion is spoken SIGH-on, the authors' hearing; not the schwa of
    # "sigh-un" the phonemizer defaults to.
    assert narrate.apply_pronunciation("sˈaɪən") == "sˈaɪˌɑn"

    class FakeTokenizer:
        def phonemize(self, text, lang):
            assert lang == "en-us"
            return "dˈɛmˈɛdʌlə ɪz hɪə"

    class FakeEngine:
        def __init__(self):
            self.tokenizer = FakeTokenizer()
            self.calls = []

        def create(self, phonemes, **kwargs):
            self.calls.append((phonemes, kwargs))
            return None, 24000

    engine = FakeEngine()
    narrate.synthesize_with_engine(engine, "Medulla is here", None, 165)
    phonemes, kwargs = engine.calls[0]
    # The engine speaks corrected phonemes, not the raw text.
    assert phonemes == "dˈɛmɛdˈuːlə ɪz hɪə"
    assert kwargs["is_phonemes"] is True
    assert kwargs["voice"] == "af_heart"

    # The engine path spells a declared acronym as its letters, so the voice
    # says R-A-M while the caption reads RAM (R037).
    assert narrate.expand_acronyms("offloads to RAM or disk") == (
        "offloads to R. A. M. or disk"
    )
    # SDK reads as its letters, S-D-K, the way the authors say it.
    assert narrate.expand_acronyms("Scion SDK defines") == (
        "Scion S. D. K. defines"
    )

    class EchoTokenizer:
        def phonemize(self, text, lang):
            assert lang == "en-us"
            return text

    class EchoEngine:
        def __init__(self):
            self.tokenizer = EchoTokenizer()
            self.calls = []

        def create(self, phonemes, **kwargs):
            self.calls.append((phonemes, kwargs))
            return None, 24000

    echo = EchoEngine()
    narrate.synthesize_with_engine(echo, "It offloads to RAM", None, 165)
    assert echo.calls[0][0] == "It offloads to R. A. M."


@pytest.mark.spec("US-EXPLAINER-VIDEO-R038")
def test_the_audit_refuses_a_blank_frame_and_a_short_beat() -> None:
    """T-051: short beats and blank frames refuse the sheet by name."""
    renderer = _load_module("render_video")
    manifest = {
        "beats": [
            {"start": 0.0, "end": 1.2, "text": "A flash of a header."},
            {"start": 1.2, "end": 5.0, "text": "A beat long enough to read."},
        ]
    }
    findings = renderer.beat_findings(manifest)
    assert len(findings) == 1
    assert "under the 2.5s floor" in findings[0]
    assert (
        renderer.beat_findings({"beats": [{"start": 0.0, "end": 3.0, "text": "Fine."}]})
        == []
    )

    blank = renderer.blank_findings(
        [
            {"content": [{"painted": False}, {"painted": False}]},
            {"content": [{"painted": True}]},
        ]
    )
    assert len(blank) == 1
    assert "blank flash" in blank[0]
    assert renderer.blank_findings([{"content": [{"painted": True}]}]) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R039")
def test_the_build_refuses_a_code_scene(tmp_path: Path) -> None:
    """T-052: the video is conceptual; a code scene refuses the build."""
    driver = _load_module("build_repo_video")
    narrate = _load_module("narrate")
    with pytest.raises(driver.BuildError) as refused:
        driver.resolve_scene(
            "code",
            "src/demo.py#L1-L2",
            {"text": "The code."},
            _fixture_repo(tmp_path),
            narrate,
            tmp_path / "wh",
            tmp_path,
            "demo",
            0,
        )
    assert "CODE_SCENE_IN_VIDEO" in str(refused.value)
    # The template carries no code painter either.
    template = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "buildCode" not in template
    assert '"code"' not in template


@pytest.mark.spec("US-EXPLAINER-VIDEO-R040")
def test_every_painted_string_contrasts_with_its_background() -> None:
    """T-053: low-contrast text refuses the sheet; readable text passes."""
    renderer = _load_module("render_video")
    # The WCAG ratio math on the very pair the video got wrong: dark
    # header text on the committed navy page.
    assert renderer.contrast_ratio((21, 36, 58), (11, 25, 48)) < 2.0
    assert renderer.contrast_ratio((248, 250, 252), (11, 25, 48)) > 10.0
    assert round(renderer.contrast_ratio((255, 255, 255), (255, 255, 255)), 6) == 1.0

    low = [
        {
            "contrast": [
                {
                    "desc": "text.title",
                    "fg": "rgb(21, 36, 58)",
                    "bg": "rgb(11, 25, 48)",
                    "size": 34,
                    "bold": True,
                    "painted": True,
                }
            ]
        }
    ]
    findings = renderer.contrast_findings(low)
    assert len(findings) == 1
    assert "CONTRAST_LOW" in findings[0]
    assert "text.title" in findings[0]

    # The same text on the light sheet the diagram asset carries reads.
    high = [
        {
            "contrast": [
                {
                    "desc": "text.title",
                    "fg": "rgb(21, 36, 58)",
                    "bg": "rgb(244, 247, 251)",
                    "size": 34,
                    "bold": True,
                    "painted": True,
                }
            ]
        }
    ]
    assert renderer.contrast_findings(high) == []

    # Unpainted and unmeasurable nodes never refuse, and a repeat of the
    # same string in another frame refuses once.
    repeats = renderer.contrast_findings(
        [
            {
                "contrast": [
                    {
                        "desc": "text.x",
                        "fg": "rgb(21, 36, 58)",
                        "bg": "rgb(11, 25, 48)",
                        "size": 20,
                        "bold": False,
                        "painted": False,
                    },
                    {
                        "desc": "text.y",
                        "fg": None,
                        "bg": None,
                        "size": 20,
                        "bold": False,
                        "painted": True,
                    },
                ]
            },
            {
                "contrast": [
                    {
                        "desc": "text.x",
                        "fg": "rgb(21, 36, 58)",
                        "bg": "rgb(11, 25, 48)",
                        "size": 20,
                        "bold": False,
                        "painted": True,
                    }
                ]
            },
            {
                "contrast": [
                    {
                        "desc": "text.x",
                        "fg": "rgb(21, 36, 58)",
                        "bg": "rgb(11, 25, 48)",
                        "size": 20,
                        "bold": False,
                        "painted": True,
                    }
                ]
            },
        ]
    )
    assert len(repeats) == 1
    assert "text.x" in repeats[0]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R044")
def test_the_build_refuses_a_lazy_enumerator() -> None:
    """T-041: a lazy terminator refuses the build by sentence index."""
    narrate = _load_module("narrate")
    driver = _load_module("build_repo_video")
    script = {
        "sentences": [
            {
                "text": "The roles are the graph database and the reasoning engine.",
            },
            {
                "text": "And many more: vectors, time and provenance.",
            },
        ]
    }
    findings = narrate.lazy_enumerator_findings(script)
    assert len(findings) == 1
    assert "LAZY_ENUMERATOR" in findings[0]
    assert "sentence 1" in findings[0]
    with pytest.raises(driver.BuildError):
        driver.gate_content(script, narrate)
    # A fully enumerated set passes the gate.
    clean = {
        "sentences": [
            {
                "text": "The roles are the graph database, the reasoning "
                "engine, the agent memory store and the context engine.",
            },
        ]
    }
    assert narrate.lazy_enumerator_findings(clean) == []
    driver.gate_content(clean, narrate)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R045")
def test_every_concept_act_closes_with_a_plain_summary() -> None:
    """T-042: an act without its marked summary refuses the build."""
    narrate = _load_module("narrate")
    driver = _load_module("build_repo_video")
    scene = {"kind": "diagram", "ref": "docs/assets/reasoning.svg"}
    act = [
        {
            "text": "The reasoning engine derives what the data implies.",
            "scene": scene,
            "terms": ["reasoning engine"],
        },
    ]
    findings = narrate.summary_findings({"sentences": act})
    assert len(findings) == 1
    assert "MISSING_ACT_SUMMARY" in findings[0]
    with pytest.raises(driver.BuildError):
        driver.gate_content({"sentences": act}, narrate)
    # The closing summary restates the act's terms in plain words, and the
    # act's own cue sentence defines the term at first use.
    closed = act + [
        {
            "text": "The reasoning engine means the part that spells out "
            "what was only implied.",
            "scene": scene,
        },
        {
            "text": "In plain words, the reasoning engine spells out what "
            "was only implied, and keeps the trail of how.",
            "scene": scene,
            "summary": True,
        },
    ]
    assert narrate.summary_findings({"sentences": closed}) == []
    driver.gate_content({"sentences": closed}, narrate)
    # A summary that names none of the act's terms refuses.
    hollow = act + [
        {
            "text": "In plain words, it remembers what connects to what.",
            "scene": scene,
            "summary": True,
        },
    ]
    findings = narrate.summary_findings({"sentences": hollow})
    assert len(findings) == 1
    assert "MISSING_ACT_SUMMARY" in findings[0]
    assert "reasoning engine" in findings[0]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R046")
def test_a_term_without_its_onramp_refuses() -> None:
    """T-043: a declared term needs its plain-language cue in its act."""
    narrate = _load_module("narrate")
    driver = _load_module("build_repo_video")
    scene = {"kind": "diagram", "ref": "docs/assets/uql-funnel.svg"}
    act = [
        {
            "text": "The plan pipeline turns the question into a plan.",
            "scene": scene,
            "terms": ["plan pipeline"],
        },
        {
            "text": "Every hop carries its provenance.",
            "scene": scene,
        },
    ]
    findings = narrate.term_onramp_findings({"sentences": act})
    assert len(findings) == 1
    assert "TERM_WITHOUT_ONRAMP" in findings[0]
    assert "plan pipeline" in findings[0]
    with pytest.raises(driver.BuildError):
        driver.gate_content({"sentences": act}, narrate)
    # The cue sentence defines the term at first use, in plain words, and
    # the act still closes with its summary.
    ramped = [
        {
            "text": "The plan pipeline means the ordered steps a question "
            "travels; it turns the question into a plan.",
            "scene": scene,
            "terms": ["plan pipeline"],
        },
        act[1],
        {
            "text": "In plain words, the plan pipeline is the ordered path "
            "your question walks, and every hop keeps its trail.",
            "scene": scene,
            "summary": True,
        },
    ]
    assert narrate.term_onramp_findings({"sentences": ramped}) == []
    driver.gate_content({"sentences": ramped}, narrate)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R019")
def test_the_declared_light_survives_the_beat_table(tmp_path: Path) -> None:
    """T-054: a sentence's declared light labels ride validation into the scene data."""
    narrate = _load_module("narrate")
    scene = {
        "kind": "diagram",
        "ref": "docs/assets/demo.svg",
        "light": ["One durable store", "Graph database"],
    }
    kept = narrate.normalize_sentences([{"text": "one", "scene": scene}])
    assert kept[0]["scene"]["light"] == ["One durable store", "Graph database"]
    beats = narrate.build_beats(kept, [(0.0, 1.0)])
    assert beats["sentences"][0]["scene"]["light"] == [
        "One durable store",
        "Graph database",
    ]
    with pytest.raises(narrate.NarrateError, match="light"):
        narrate.normalize_sentences(
            [{"text": "x", "scene": {"kind": "quote", "ref": "r", "light": "One"}}]
        )
    with pytest.raises(narrate.NarrateError, match="light"):
        narrate.normalize_sentences(
            [{"text": "x", "scene": {"kind": "quote", "ref": "r", "light": [" ", "ok"]}}]
        )
    assert narrate.svg_light_labels(
        "<svg><text>Graph database</text></svg>",
        ["One durable store", "Graph database"],
    ) == ["Graph database"]
    driver = _load_module("build_repo_video")
    repo = tmp_path / "demo-engine"
    (repo / "docs" / "assets").mkdir(parents=True)
    (repo / "docs" / "assets" / "demo.svg").write_text(
        "<svg><g><text>Graph database</text></g>"
        "<g><text>Nothing here</text></g></svg>",
        encoding="utf-8",
    )
    beat = {
        "text": "The graph database holds the facts.",
        "scene": {
            "kind": "diagram",
            "ref": "docs/assets/demo.svg",
            "light": ["Graph database"],
        },
    }
    data = driver.resolve_scene(
        "diagram", "docs/assets/demo.svg", beat, repo,
        narrate, tmp_path / "wh", tmp_path, "demo", 0,
    )
    assert data["light"] == ["Graph database"]
    assert data["focus"] == ["Graph database"]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R048")
def test_the_audit_refuses_text_that_spills_its_container() -> None:
    """T-056: no painted string spills its card or sits on another."""
    render = _load_module("render_video")
    # A label that crosses its card's edge refuses, naming the string and
    # the spill; a label the card fully carries passes.
    spill = [
        {
            "overflow": [
                {
                    "kind": "container",
                    "desc": "text.label",
                    "text": "Agent memory store",
                    "spill": 12.5,
                }
            ]
        }
    ]
    findings = render.overflow_findings(spill)
    assert len(findings) == 1
    assert "TEXT_OVERFLOW" in findings[0]
    assert "Agent memory store" in findings[0]
    assert "12.5" in findings[0]
    assert render.overflow_findings([{"overflow": []}]) == []
    # Two strings that sit on each other refuse by name.
    overlap = [
        {
            "overflow": [
                {
                    "kind": "overlap",
                    "desc": "text",
                    "text": "Graph database / Medulla",
                    "spill": 0.5,
                }
            ]
        }
    ]
    overlap_findings = render.overflow_findings(overlap)
    assert overlap_findings
    assert "sit on each other" in overlap_findings[0]
    # The audit probe measures each SVG string against the card of its
    # group — or the sheet backdrop for a top-level label — before it paints.
    assert "containerBox" in render.AUDIT_PROBE_JS
    assert "data-backdrop" in render.AUDIT_PROBE_JS
    assert "overflow" in render.AUDIT_PROBE_JS
    # HTML blocks alike: every painted HTML string is measured against the
    # box that carries it — its own decorated face, the nearest decorated
    # ancestor or the frame — and against its siblings.
    assert "htmlTextNodes" in render.AUDIT_PROBE_JS
    assert "htmlContainer" in render.AUDIT_PROBE_JS
    assert "hasFace" in render.AUDIT_PROBE_JS
    # The two-level zoom: a settled detail sheet carries an opaque cover
    # over the overview, and the audit never measures what the viewer
    # cannot see — the cover hides the overview beneath it.
    assert "detailCovers" in render.AUDIT_PROBE_JS
    assert "diagram-detail" in render.AUDIT_PROBE_JS


@pytest.mark.spec("US-EXPLAINER-VIDEO-R049")
def test_the_scene_zooms_into_a_detail_sheet_and_back(tmp_path: Path) -> None:
    """T-057: the act zooms into a detail sheet and back, never deeper."""
    narrate = _load_module("narrate")
    driver = _load_module("build_repo_video")
    render = _load_module("render_video")
    # A detail declared as a nested scene is deeper than the two zoom
    # levels and refuses the build by name.
    with pytest.raises(narrate.NarrateError, match="ZOOM_DEPTH_EXCEEDED"):
        narrate.normalize_sentences(
            [
                {
                    "text": "x",
                    "scene": {
                        "kind": "diagram",
                        "ref": "docs/assets/a.svg",
                        "detail": {"kind": "diagram", "ref": "docs/assets/b.svg"},
                    },
                }
            ]
        )
    # A leaf detail rides the sentence into the beat table.
    sentences = narrate.normalize_sentences(
        [
            {
                "text": "x",
                "scene": {
                    "kind": "diagram",
                    "ref": "docs/assets/a.svg",
                    "detail": "docs/assets/b.svg",
                },
            }
        ]
    )
    assert sentences[0]["scene"]["detail"] == "docs/assets/b.svg"
    # The build resolves the declared detail into the scene: the sheet the
    # camera zooms into is the deep-dive SVG, and the ref rides along.
    repo = tmp_path / "zoom-demo"
    (repo / "docs" / "assets").mkdir(parents=True)
    (repo / "docs" / "assets" / "a.svg").write_text(
        "<svg><g><text>Engine hub</text></g></svg>", encoding="utf-8"
    )
    (repo / "docs" / "assets" / "b.svg").write_text(
        "<svg><g><text>Deep dive</text></g></svg>", encoding="utf-8"
    )
    beat = {
        "text": "Inside the engine hub.",
        "scene": {
            "kind": "diagram",
            "ref": "docs/assets/a.svg",
            "detail": "docs/assets/b.svg",
        },
    }
    data = driver.resolve_scene(
        "diagram", "docs/assets/a.svg", beat, repo,
        narrate, tmp_path / "wh", tmp_path, "demo", 0,
    )
    assert data["detail"] == "<svg><g><text>Deep dive</text></g></svg>"
    assert data["detail_ref"] == "docs/assets/b.svg"
    # The template drills the two levels by camera zoom: the overview
    # camera zooms into the named box and the sheet takes the frame whole
    # at the zoom peak, the drill-out folds the sheet back into its box on
    # the map. The fade mechanics are gone — the sheet's opacity is only
    # ever 0 or 1 (R053) — and the sheet stays hidden at rest so the audit
    # never measures a deep-dive that is not on screen.
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "diagram-detail" in text
    assert "paintDetail" in text
    assert "drillIn" in text and "drillOut" in text
    assert "zoomLevel" not in text
    # A second drill-in on the same map refuses the build: every picture
    # is seen once and the overview returns only as its own zoom-out.
    drilled = {
        "beats": [
            {"scene": {"kind": "diagram", "data": {
                "svg": "docs/assets/a.svg", "labels": ["Engine hub"]}}},
            {"scene": {"kind": "diagram", "data": {
                "svg": "docs/assets/a.svg", "labels": ["Engine hub"],
                "detail": "<svg></svg>"}}},
            {"scene": {"kind": "diagram", "data": {
                "svg": "docs/assets/a.svg", "labels": ["Engine hub"]}}},
            {"scene": {"kind": "diagram", "data": {
                "svg": "docs/assets/a.svg", "labels": ["Engine hub"],
                "detail": "<svg></svg>"}}},
        ]
    }
    repeated = driver.drill_repetition_findings(drilled)
    assert len(repeated) == 1
    assert "DRILL_REPEATED" in repeated[0]
    assert "Engine hub" in repeated[0]
    # One drill — in then out — is the intended hold and passes.
    one_drill = {"beats": drilled["beats"][:2] + [{"scene": {
        "kind": "diagram", "data": {
            "svg": "docs/assets/a.svg", "labels": ["Engine hub"]}}}]}
    assert driver.drill_repetition_findings(one_drill) == []
    # The audit measures every painted string in the scene — the deep-dive
    # sheet included — so both levels are gated by the same refusals.
    assert '#scene svg text' in render.AUDIT_PROBE_JS


def _serve(directory: Path):
    """A quiet HTTP server over a directory on an ephemeral port."""
    import functools
    import http.server
    import threading

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_args) -> None:
            pass

    handler = functools.partial(Quiet, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def _chromium_or_skip():
    from playwright.sync_api import sync_playwright

    playwright = sync_playwright().start()
    try:
        browser = playwright.chromium.launch()
    except Exception:
        playwright.stop()
        pytest.skip("headless chromium is not available for the drill test")
    return playwright, browser


@pytest.mark.spec("US-EXPLAINER-VIDEO-R053")
def test_the_drill_is_a_zoom_not_a_fade(tmp_path: Path) -> None:
    """T-061: the sheet's opacity is only ever 0 or 1 through the drill.

    The fixture scene carries one overview with a declared detail sheet:
    the drill-in zooms the camera into the named box and the sheet takes
    the frame whole at the zoom peak; the drill-out folds the sheet back
    into its box on the map. Sampled across both, the sheet's opacity is
    never between 0 and 1, and a report caught mid-blend refuses.
    """
    render = _load_module("render_video")
    overview = (
        '<svg viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg">'
        '<g><rect x="60" y="60" width="420" height="180" fill="#c8d2c4"/>'
        '<text x="90" y="160" font-size="42">Engine hub</text></g>'
        '<g><rect x="700" y="400" width="420" height="180" fill="#c8d2c4"/>'
        '<text x="730" y="500" font-size="42">Planner</text></g>'
        "</svg>"
    )
    detail = (
        '<svg viewBox="0 0 1600 900" xmlns="http://www.w3.org/2000/svg">'
        '<g><rect x="60" y="60" width="1200" height="600" fill="#d4dcd0"/>'
        '<text x="120" y="300" font-size="48">Deep dive</text></g>'
        "</svg>"
    )
    base = {
        "title": "Demo",
        "tagline": "",
        "tokens": {},
        "beats": [
            {
                "start": 0.0,
                "end": 8.0,
                "text": "Inside the engine hub.",
                "scene": {
                    "kind": "diagram",
                    "data": {
                        "svg": overview,
                        "labels": ["docs/assets/a.svg"],
                        "focus": ["Engine hub"],
                        "light": [],
                        "detail": detail,
                    },
                },
            },
            {
                "start": 8.0,
                "end": 16.0,
                "text": "Back to the whole map.",
                "scene": {
                    "kind": "diagram",
                    "data": {
                        "svg": overview,
                        "labels": ["docs/assets/a.svg"],
                        "focus": ["Planner"],
                        "light": [],
                    },
                },
            },
        ],
    }
    (tmp_path / "scene.html").write_text(
        (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    (tmp_path / "manifest.json").write_text(
        json.dumps(base), encoding="utf-8"
    )
    server = _serve(tmp_path)
    playwright, browser = _chromium_or_skip()
    try:
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.goto(f"http://127.0.0.1:{server.server_port}/scene.html")
        page.evaluate("() => window.__ASSETS_READY")
        scale = lambda style: float(
            re.search(r"scale\(([0-9.]+)\)", style).group(1)
        ) if "scale(" in style else 1.0

        def sample(t: float) -> dict:
            page.evaluate("(t) => window.renderAtTime(t)", t)
            return page.evaluate(
                """() => {
                    const sheet = document.getElementById("diagram-detail");
                    const svg = document.querySelector("#diagram-svg svg");
                    return {
                        opacity: getComputedStyle(sheet).opacity,
                        visibility: getComputedStyle(sheet).visibility,
                        sheet: sheet.style.transform,
                        map: svg.style.transform,
                    };
                }"""
            )

        # Drill-in: the camera zooms into the named box while the sheet
        # stays hidden — movement, never a blend.
        early = sample(0.3)
        assert early["opacity"] == "0"
        assert early["visibility"] == "hidden"
        assert scale(early["map"]) > 1.0, "the camera must zoom into the box"
        # The zoom peak: the sheet takes the frame whole, opaque.
        settled = sample(1.7)
        assert settled["opacity"] == "1"
        assert settled["visibility"] == "visible"
        assert sample(7.9)["opacity"] == "1"
        # Drill-out: the sheet folds back into its box on the map, still
        # opaque — geometry, never an opacity blend.
        folding = sample(8.3)
        assert folding["opacity"] == "1"
        assert scale(folding["sheet"]) < 1.0, "the sheet must shrink to its box"
        # The fold completes: the map takes the frame at the whole view.
        home = sample(9.8)
        assert home["opacity"] == "0"
        assert home["visibility"] == "hidden"
        assert scale(home["map"]) == 1.0
        assert sample(12.0)["opacity"] == "0"
    finally:
        browser.close()
        playwright.stop()
        server.shutdown()
    # Every picture is seen once: the opacity report is only ever 0 or 1,
    # and a report caught mid-blend refuses (R053).
    assert (
        render.blend_findings(
            [{"detail_opacity": 0.0}, {"detail_opacity": 1.0},
             {"detail_opacity": None}, {}]
        )
        == []
    )
    blended = render.blend_findings([{"detail_opacity": 0.42}])
    assert len(blended) == 1
    assert "mid-blend" in blended[0]


@pytest.mark.spec("US-EXPLAINER-VIDEO-R054")
def test_the_audit_refuses_a_sparse_page(tmp_path: Path) -> None:
    """T-063: a diagram page more than forty percent bare refuses."""
    from PIL import Image, ImageDraw

    render = _load_module("render_video")
    cols, rows = render.EMPTY_SPACE_COLS, render.EMPTY_SPACE_ROWS
    bg = bytes((233, 237, 229)) * (cols * rows)
    assert render._empty_fraction(bg) == 1.0
    # Half the frame painted: the bare fraction is the other half.
    half = bytearray(bg)
    for y in range(rows):
        half[y * cols * 3 + (cols // 2) * 3: y * cols * 3 + cols * 3] = (
            bytes((20, 30, 40)) * (cols // 2)
        )
    assert abs(render._empty_fraction(bytes(half)) - 0.5) < 0.01
    # Within tolerance of the row's background counts as bare; beyond it,
    # painted.
    tol = bytearray(bg)
    tol[0:3] = bytes((233 + 10, 237 + 10, 229 + 10))
    tol[3:6] = bytes((233 + 20, 237, 229))
    assert render._empty_fraction(bytes(tol)) == 1.0 - 1.0 / (cols * rows)

    def solid(color: tuple) -> bytes:
        return _png_bytes(Image.new("RGB", (1920, 1080), color))

    # A dense diagram page: content boxes over the background margins, the
    # way a real painted frame sits — not one flat color, which reads as
    # bare background by definition.
    dense_image = Image.new("RGB", (1920, 1080), (233, 237, 229))
    ImageDraw.Draw(dense_image).rectangle((100, 100, 1820, 980), fill=(20, 30, 40))
    sparse = solid((233, 237, 229))
    dense = _png_bytes(dense_image)
    ffmpeg = "ffmpeg"
    findings = render.empty_space_findings(
        [sparse, dense, sparse],
        ["svg:docs/assets/a.svg", "svg:docs/assets/a.svg", "kind:title"],
        [1.0, 2.0, 3.0],
        0.40,
        ffmpeg,
    )
    # The sparse diagram frame refuses, naming the frame and the visual;
    # the dense frame passes and the non-diagram frame is never measured.
    assert len(findings) == 1
    assert "bare background" in findings[0]
    assert "1.00s" in findings[0] and "svg:docs/assets/a.svg" in findings[0]
    assert render.empty_space_findings(
        [dense], ["svg:docs/assets/a.svg"], [1.0], 0.40, ffmpeg
    ) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R052")
def test_the_build_refuses_a_wall_of_on_screen_text(tmp_path: Path, monkeypatch) -> None:
    """T-060: the screen carries keywords and short phrases, never a wall."""
    driver = _load_module("build_repo_video")
    render = _load_module("render_video")
    # Derived prose caps to its first sentence; a long single sentence caps
    # at the word boundary.
    prose = (
        "Medulla is a knowledge engine for agents. It provides spec families "
        "behind one planner. It reasons over graphs and remembers."
    )
    assert driver.cap_block_text(prose) == (
        "Medulla is a knowledge engine for agents."
    )
    long_run = " ".join(["word"] * 40)
    assert len(driver.cap_block_text(long_run).split()) == driver.BLOCK_WORD_CAP
    # The build-side scan names the scene and the block past the ceiling.
    wall_text = " ".join(["the engine holds every fact"] * 5 + ["the fleet could ask of it"])
    wall_manifest = {
        "beats": [
            {
                "scene": {
                    "kind": "quote",
                    "data": {"text": wall_text},
                }
            },
            {
                "scene": {
                    "kind": "stat",
                    "data": {"stats": [{"label": "spec rows", "value": 6274}]},
                }
            },
        ]
    }
    findings = driver.block_text_findings(wall_manifest)
    assert findings
    assert "TEXT_WALL" in findings[0]
    assert "scene 0 (quote)" in findings[0]
    # A manifest of keyword blocks passes.
    clean_manifest = {
        "beats": [wall_manifest["beats"][1]],
    }
    assert driver.block_text_findings(clean_manifest) == []
    # The SVG file content never counts as a painted block.
    assert driver.scene_text_blocks(
        {"svg": "<svg>" + "word " * 500 + "</svg>", "labels": ["docs/a.svg"]}
    ) == ["docs/a.svg"]
    # A terminal scene carries only its install command: an import or a
    # REPL excerpt refuses the build; the install passes through.
    narrate = SimpleNamespace(redact_local_paths=lambda text: text)
    beat = {"text": "x", "scene": {"kind": "terminal", "ref": "python -c import"}}
    with pytest.raises(driver.BuildError, match="TEXT_WALL"):
        driver.resolve_scene(
            "terminal", "python -c \"import medulla\"", beat, tmp_path,
            narrate, tmp_path / "wh", tmp_path, "demo", 0,
        )
    monkeypatch.setattr(
        driver, "terminal_data", lambda *a, **k: {"command": "pip install demo"}
    )
    install_beat = {
        "text": "x",
        "scene": {"kind": "terminal", "ref": "pip install demo"},
    }
    data = driver.resolve_scene(
        "terminal", "pip install demo", install_beat, tmp_path,
        narrate, tmp_path / "wh", tmp_path, "demo", 0,
    )
    assert data == {"command": "pip install demo"}
    # The audit measures the rendered density: a block past the ceiling, a
    # block reading as a paragraph and a scene past the ceiling refuse; a
    # keyword frame passes.
    wide = [{"density": [{"desc": "div.note", "words": 30, "text": "w " * 30}]}]
    assert render.text_density_findings(wide)
    paragraph = [
        {
            "density": [
                {
                    "desc": "div.lead",
                    "words": 14,
                    "text": "One reads as a paragraph. Two reads the same way.",
                }
            ]
        }
    ]
    assert any("paragraph" in finding for finding in render.text_density_findings(paragraph))
    scene_over = [
        {
            "density": [
                {"desc": "text.label", "words": 8, "text": "eight words here"}
                for _ in range(25)
            ]
        }
    ]
    assert any("scene ceiling" in finding for finding in render.text_density_findings(scene_over))
    assert render.text_density_findings(
        [{"density": [{"desc": "text.label", "words": 3, "text": "Graph database"}]}]
    ) == []
    # The probe measures the density of every painted block, and the audit
    # wiring carries the scan into the refusal list.
    assert "density" in render.AUDIT_PROBE_JS
    wired_frame = {
        "caption": {"top": 876, "bottom": 1016, "left": 100, "right": 1800},
        "content": [],
        "density": [{"desc": "div.note", "words": 30, "text": "w " * 30}],
    }
    wired = render.audit_findings(
        {"beats": []}, [], [], [], [], [wired_frame], 12.0, 10,
    )
    assert any("TEXT_WALL" in finding for finding in wired)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R050")
def test_every_hard_term_carries_a_note_or_an_onramp() -> None:
    """T-058: a hard term is defined in voice or on the quiet note."""
    narrate = _load_module("narrate")
    driver = _load_module("build_repo_video")
    # The note validates: a map of term to one plain line.
    sentences = narrate.normalize_sentences(
        [
            {
                "text": "The engine applies Ebbinghaus decay to memory.",
                "scene": {"kind": "diagram", "ref": "docs/assets/decay.svg"},
                "note": {"Ebbinghaus decay": "memory fades unless revisited"},
            }
        ]
    )
    assert sentences[0]["note"] == {
        "Ebbinghaus decay": "memory fades unless revisited"
    }
    with pytest.raises(narrate.NarrateError, match="note"):
        narrate.normalize_sentences(
            [
                {
                    "text": "x",
                    "scene": {"kind": "quote", "ref": "r"},
                    "note": "not a map",
                }
            ]
        )
    with pytest.raises(narrate.NarrateError, match="note"):
        narrate.normalize_sentences(
            [
                {
                    "text": "x",
                    "scene": {"kind": "quote", "ref": "r"},
                    "note": {"RowSet": " "},
                }
            ]
        )
    # The note rides the beat table so the template paints it with the
    # sentence that speaks the term.
    beats = narrate.build_beats(sentences, [(0.0, 3.0)])
    assert beats["sentences"][0]["note"] == {
        "Ebbinghaus decay": "memory fades unless revisited"
    }
    # A term with neither an on-ramp nor a note refuses the build; either
    # channel alone carries it.
    bare = {
        "sentences": [
            {
                "text": "The RowSet count tells the story.",
                "scene": {"kind": "stat", "ref": "specs"},
                "terms": ["RowSet"],
            }
        ]
    }
    findings = narrate.term_helper_findings(bare)
    assert len(findings) == 1
    assert "TERM_WITHOUT_HELPER" in findings[0]
    assert "RowSet" in findings[0]
    with pytest.raises(driver.BuildError):
        driver.gate_content(bare, narrate)
    noted = {
        "sentences": [
            {
                "text": "The RowSet count tells the story.",
                "scene": {"kind": "stat", "ref": "specs"},
                "terms": ["RowSet"],
                "note": {"RowSet": "the table of results the engine returns"},
            }
        ]
    }
    assert narrate.term_helper_findings(noted) == []
    ramped = {
        "sentences": [
            {
                "text": "The RowSet means the table of results the engine returns.",
                "scene": {"kind": "stat", "ref": "specs"},
                "terms": ["RowSet"],
            }
        ]
    }
    assert narrate.term_helper_findings(ramped) == []
    # The template paints the quiet note card in the reserved band, timed
    # to the sentence that speaks the term.
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "note-card" in text
    assert "updateNoteCard" in text
    assert "note-term" in text
    assert "note-line" in text


@pytest.mark.spec("US-EXPLAINER-VIDEO-R051")
def test_the_brand_logo_paints_title_endcard_and_corner(tmp_path: Path) -> None:
    """T-059: the repository's brand mark wears the film."""
    driver = _load_module("build_repo_video")
    repo = tmp_path / "brand-demo"
    (repo / "docs" / "video").mkdir(parents=True)
    (repo / "docs" / "assets").mkdir(parents=True)
    brand = b"\x89PNG\r\n\x1a\nfake-bytes"
    (repo / "docs" / "assets" / "brand.png").write_bytes(brand)
    (repo / "docs" / "video" / "scene.json").write_text(
        json.dumps(
            {
                "title": "Demo",
                "tagline": "A demo engine.",
                "logo": "docs/assets/brand.png",
            }
        ),
        encoding="utf-8",
    )
    beats = {
        "duration": 2.0,
        "sentences": [
            {
                "start": 0.0,
                "end": 2.0,
                "text": "One.",
                "beat": "hook",
                "scene": {"kind": "title", "ref": "repo"},
            },
        ],
    }
    narrate = SimpleNamespace(
        repo_readme_lead=lambda path: "Demo engine.",
        repo_spec_counts=lambda path: {"families": [], "total_rows": 0},
        redact_local_paths=lambda text: text,
        video_claim_findings=lambda path, manifest: [],
    )
    manifest, _ = driver.build_manifest(
        repo, {"topic": "Demo"}, beats, narrate, {}, None,
        tmp_path / "wh", tmp_path, "demo",
    )
    assert manifest["logo"] == (
        "data:image/png;base64," + base64.b64encode(brand).decode("ascii")
    )
    # A repository without a logo paints no brand.
    bare = tmp_path / "bare-demo"
    (bare / "docs" / "video").mkdir(parents=True)
    (bare / "docs" / "video" / "scene.json").write_text(
        json.dumps({"title": "Bare", "tagline": "No mark."}),
        encoding="utf-8",
    )
    bare_manifest, _ = driver.build_manifest(
        bare, {"topic": "Bare"}, beats, narrate, {}, None,
        tmp_path / "wh", tmp_path, "bare",
    )
    assert bare_manifest["logo"] is None
    # The template paints the mark on the title and the end card and wears
    # it in the quiet corner across the acts, never over title or end card.
    text = (TEMPLATES / "repo_scene.html").read_text(encoding="utf-8")
    assert "title-logo" in text
    assert "end-logo" in text
    assert "updateCornerMark" in text
    assert 'kind === "title"' in text
    assert 'kind === "endcard"' in text
