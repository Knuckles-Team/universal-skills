"""explainer-video: automated tests for the spec rows (US-EXPLAINER-VIDEO).

Every test reads committed files, runs a pure function over fixtures, or
enters a script CLI in-process. No test reaches the network, a browser or a
voice engine.
"""

from __future__ import annotations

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

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "universal_skills" / "skills" / "explainer-video"
SCRIPTS = SKILL_DIR / "scripts"
# the scripts import each other as the command line does
sys.path.insert(0, str(SCRIPTS))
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
    assert len(scripts) == 12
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
        if script.name != "page_audit.py":  # a module without a command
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


def test_a_script_says_how_a_name_is_spoken() -> None:
    """R037: the voice says the spoken form of a name; the written text has no part in it."""
    narrate = _load_module("narrate")
    spoken = {"Mailmonk": "mail monk", "Mailmonk Pro": "/prˈoʊ/"}
    assert narrate.spoken_parts("It visits Mailmonk, and waits.", spoken) == [
        ("text", "It visits "), ("text", "mail monk"), ("text", ", and waits."),
    ]
    # The longer name wins, and a word that only begins alike is left alone.
    assert narrate.spoken_parts("Mailmonk Pro", spoken) == [("phonemes", "prˈoʊ")]
    assert narrate.spoken_parts("Mailmonks", spoken) == [("text", "Mailmonks")]
    assert narrate.spoken_parts("Mailmonk", {}) == [("text", "Mailmonk")]

    class Echo:
        said = ""

        def __init__(self):
            self.tokenizer = self

        def phonemize(self, text, lang):
            return text.strip()

        def create(self, phonemes, **kwargs):
            self.said = phonemes
            return None, 24000

    engine = Echo()
    narrate.synthesize_with_engine(engine, "It visits Mailmonk, then Mailmonk Pro.", None, 165, spoken)
    assert "mail monk" in engine.said and "prˈoʊ" in engine.said
    assert "Mailmonk" not in engine.said and "/" not in engine.said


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


@pytest.mark.spec("US-EXPLAINER-VIDEO-R040")
def test_every_painted_string_contrasts_with_its_background() -> None:
    """T-053: low-contrast text refuses the sheet; readable text passes."""
    renderer = _load_module("page_audit")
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


@pytest.mark.spec("US-EXPLAINER-VIDEO-R055")
def test_the_world_library_is_pure_and_bound_to_words(tmp_path: Path) -> None:
    """R055: frames depend on time and case only; moments hang on words."""
    modules = sorted((TEMPLATES / "world").rglob("*.js"))
    assert modules
    impure = r"Date\.now|new Date|Math\.random|performance\.now|setTimeout|https?://(?!www\.w3\.org)"
    for module in modules:
        source = module.read_text(encoding="utf-8")
        assert not re.search(impure, source), module.name
        # A scene that holds a name of one case can not play another one.
        assert not re.search(r"(?i)\b(Ida|Tom|Lea|Pia|Sami|Mossgate|Underroot|arbora|medulla)\b", source), module.name

    world = _load_module("world_film")
    narrate = _load_module("narrate")
    sentences = narrate.normalize_sentences(
        [
            {"id": "one", "text": "Ask here.", "pause": 1.5},
            {"id": "two", "text": "It may open."},
        ]
    )
    folder = tmp_path / "sentences"
    folder.mkdir()
    for index in range(2):
        narrate._write_pcm_wav(folder / f"s{index:03d}.wav", b"\x01\x00" * 24000, 24000)
    spans, pcm, rate = narrate.measured_spans(sentences, tmp_path, 0.25)
    assert spans[1][0] == pytest.approx(2.5)
    assert len(pcm) / (2 * rate) == pytest.approx(3.5)

    beats = narrate.build_beats(sentences, spans)
    assert world.cue_time(beats, "two", lead=1.0) == pytest.approx(3.5)
    assert world.cue_time(beats, "two:may+0.5", lead=1.0) > 4.0
    for bad in ("three", "two:never", "two may"):
        with pytest.raises(world.FilmError):
            world.cue_time(beats, bad)


@pytest.mark.spec("US-EXPLAINER-VIDEO-R016")
def test_the_page_audit_refuses_a_planted_leak() -> None:
    """R016: a page that names the build host is refused, with its place."""
    audit = _load_module("page_audit")
    clean = {"title": "Demo", "tagline": "a demo engine"}
    assert audit.findings(clean, [{"text": "start with one install"}]) == []
    planted = (
        "planted /var/tmp/lanes/demo/tmp/render-venv/lib/x/site-packages "
        "and ~dev/checkouts/demo and 10.1.2.3 and oc-validate"
    )
    joined = "\n".join(audit.findings(clean, [{"text": "fine"}, {"text": planted}]))
    for part in ("rendered frame 1", "local-absolute-path", "home-dir",
                 "private-address", "internal-tool"):
        assert part in joined
    assert "manifest title: home-dir" in "\n".join(
        audit.findings({"title": "~dev/checkouts/demo"}, [])
    )


@pytest.mark.spec("US-EXPLAINER-VIDEO-R034")
def test_markdown_and_error_text_refuses_the_page() -> None:
    """R034: markup and failure messages never reach a viewer."""
    audit = _load_module("page_audit")
    text = "The `demo` **provides** x\nTraceback (most recent call last)\nKeyError: x"
    joined = "\n".join(audit.text_findings({"rendered frame 0": text}))
    for rule in ("inline-code", "emphasis", "traceback", "exception"):
        assert rule in joined
    assert audit.text_findings({"rendered frame 0": "The demo provides x."}) == []


@pytest.mark.spec("US-EXPLAINER-VIDEO-R048")
def test_the_page_audit_refuses_text_that_spills_or_collides() -> None:
    """R048: a string outside its frame or upon another one is refused by name."""
    audit = _load_module("page_audit")
    spill = {"kind": "container", "desc": "div#title", "text": "A long title", "spill": 12.5}
    overlap = {"kind": "overlap", "desc": "text", "text": "One / Two", "spill": 1}
    first, second = audit.overflow_findings([{"overflow": [spill, overlap]}])
    assert "TEXT_OVERFLOW" in first and "A long title" in first and "12.5" in first
    assert "sit on each other" in second
    assert audit.overflow_findings([{"overflow": []}]) == []
