#!/usr/bin/env python3
"""Narration and beat timing for the explainer-video skill.

Writes the narration audio and a deterministic beat table:

- sentence boundaries measured from the synthesized audio,
- word times inside a sentence allocated by syllable weight,
- a fixed breath gap between sentences.

Voices, free and local by default:

- provided: a narration audio file from any service (``--narration``); paid
  voices stay outside this skill and no key is ever read or stored,
- local: an importable local neural engine when the running Python can
  import it (``--engine local``),
- espeak: the espeak-ng command-line voice (free, local).

Usage:
  python scripts/narrate.py --init --topic "What if the Sun vanished?" --out project/script.json
  python scripts/narrate.py --script project/script.json --out-dir project/assets
  python scripts/narrate.py --script project/script.json --out-dir project/assets --narration voice.wav
"""

from __future__ import annotations

import argparse
import importlib
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

SAMPLE_RATE = 22050
DEFAULT_GAP = 0.24
DEFAULT_SPEED = 165  # words per minute

BEAT_SKELETON = [
    ("hook", "What if {topic}?"),
    ("framing", "Here is what would happen, one step at a time."),
    ("scale", "First, look at the scale of it."),
    ("personal", "Now bring it close enough to touch."),
    ("twist", "And here is the part nobody expects."),
    ("stat", "Remember one number: the whole story in a single figure."),
    ("callback", "So the answer is simple, and strange."),
]


class NarrateError(RuntimeError):
    """A refusal with a recovery hint for the person running the CLI."""


def count_syllables(word: str) -> int:
    """Count syllables of one token with a vowel-group heuristic.

    Pure punctuation counts as one weight so token order never collapses.
    """
    letters = re.sub(r"[^a-z]", "", word.lower())
    if not letters:
        return 1
    groups = re.findall(r"[aeiouy]+", letters)
    count = len(groups)
    if letters.endswith("e") and not letters.endswith(("le", "ee")) and count > 1:
        count -= 1
    return max(1, count)


def split_tokens(text: str) -> list[str]:
    """Split a sentence into word tokens, keeping the original spelling."""
    return [
        token for token in text.split() if token.strip(" \t\n,.!?;:\"'")
    ] or text.split()


def allocate_span(
    weights: list[float], start: float, end: float
) -> list[tuple[float, float]]:
    """Split ``[start, end]`` into pieces proportional to ``weights``.

    The pieces are monotonic, cover the span exactly, and refuse a non-positive
    total weight so a silent sentence cannot invent time.
    """
    total = math.fsum(weights)
    if total <= 0:
        raise NarrateError("cannot allocate time over zero weight")
    if end < start:
        raise NarrateError(f"span end {end} precedes start {start}")
    pieces: list[tuple[float, float]] = []
    cursor = start
    for weight in weights:
        piece = (end - start) * weight / total
        pieces.append((cursor, cursor + piece))
        cursor += piece
    pieces[-1] = (pieces[-1][0], end)
    return pieces


def normalize_sentences(raw: object, require_scene: bool = False) -> list[dict]:
    """Accept ``["text", ...]`` or ``[{"beat": ..., "text": ..., "scene": ...}, ...]``.

    With ``require_scene`` every object sentence must carry a ``scene`` of a
    known kind plus a non-empty ``ref``; a ``scene`` anywhere is validated.
    """
    if not isinstance(raw, list) or not raw:
        raise NarrateError("the script needs a non-empty 'sentences' list")
    sentences: list[dict] = []
    for index, item in enumerate(raw):
        if isinstance(item, str):
            text, beat, scene = item.strip(), None, None
            if require_scene:
                raise NarrateError(
                    f"sentence {index} is a bare string; a repository-style "
                    "script needs one object per sentence with a scene"
                )
        elif isinstance(item, dict):
            text = str(item.get("text") or "").strip()
            beat = str(item.get("beat") or "").strip() or None
            scene = validate_scene(item.get("scene"), index)
            if require_scene and scene is None:
                raise NarrateError(
                    f"sentence {index} declares no scene; every sentence of a "
                    "repository-style script paints one"
                )
        else:
            raise NarrateError(f"sentence {index} is neither a string nor an object")
        if not text:
            raise NarrateError(f"sentence {index} is empty")
        entry: dict = {"beat": beat, "text": text}
        if scene is not None:
            entry["scene"] = scene
        sentences.append(entry)
    return sentences


def validate_scene(scene: object, index: int) -> dict | None:
    """Validate one declared scene: a known kind plus a non-empty ref."""
    if scene is None:
        return None
    if not isinstance(scene, dict):
        raise NarrateError(f"sentence {index} holds a scene that is not an object")
    kind = str(scene.get("kind") or "").strip()
    if kind not in SCENE_KINDS:
        raise NarrateError(
            f"sentence {index} declares scene kind {kind!r}; the kinds are "
            + ", ".join(SCENE_KINDS)
        )
    ref = scene.get("ref")
    if not isinstance(ref, str) or not ref.strip():
        raise NarrateError(f"sentence {index} declares scene {kind!r} with no ref")
    return {"kind": kind, "ref": ref.strip()}


def build_beats(sentences: list[dict], spans: list[tuple[float, float]]) -> dict:
    """Assemble the beat table from sentence spans measured or allocated."""
    if len(spans) != len(sentences):
        raise NarrateError("every sentence needs one measured span")
    table_sentences = []
    for index, (sentence, (start, end)) in enumerate(
        zip(sentences, spans, strict=True)
    ):
        tokens = split_tokens(sentence["text"])
        weights = [float(count_syllables(token)) for token in tokens]
        word_spans = allocate_span(weights, start, end)
        words = [
            {
                "word": token,
                "start": round(word_start, 4),
                "end": round(word_end, 4),
                "syllables": count_syllables(token),
            }
            for token, (word_start, word_end) in zip(tokens, word_spans, strict=True)
        ]
        entry = {
            "index": index,
            "beat": sentence["beat"],
            "text": sentence["text"],
            "start": round(start, 4),
            "end": round(end, 4),
            "words": words,
        }
        if sentence.get("scene") is not None:
            entry["scene"] = sentence["scene"]
        table_sentences.append(entry)
    duration = table_sentences[-1]["end"] if table_sentences else 0.0
    return {
        "generated_by": "narrate.py",
        "duration": round(duration, 4),
        "sentences": table_sentences,
    }


def _write_pcm_wav(path: Path, pcm: bytes, sample_rate: int) -> None:
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(pcm)


def _read_pcm_wav(path: Path) -> tuple[bytes, int]:
    try:
        with wave.open(str(path), "rb") as handle:
            if handle.getnchannels() != 1 or handle.getsampwidth() != 2:
                raise NarrateError(
                    f"{path} is not mono 16-bit PCM; convert it with ffmpeg first"
                )
            pcm = handle.readframes(handle.getnframes())
            return pcm, handle.getframerate()
    except wave.Error as exc:
        raise NarrateError(f"{path} is not readable PCM: {exc}") from exc


def espeak_path() -> str | None:
    """Return the system voice command, free and local, when installed."""
    return shutil.which("espeak-ng") or shutil.which("espeak")


def local_engine_importable() -> bool:
    """True when the optional local Kokoro engine can be imported here."""
    try:
        return importlib.import_module("kokoro_onnx") is not None
    except ImportError:
        return False


def synthesize_espeak(text: str, out_wav: Path, voice: str | None, speed: int) -> None:
    executable = espeak_path()
    if executable is None:
        raise NarrateError(
            "no local voice found; install espeak-ng or pass --narration <file> "
            "with audio from any service"
        )
    with tempfile.TemporaryDirectory(prefix="narrate-") as temp_dir:
        text_file = Path(temp_dir) / "sentence.txt"
        text_file.write_text(text, encoding="utf-8")
        command = [executable]
        if voice:
            command += ["-v", voice]
        command += ["-w", str(out_wav), "-s", str(speed), "-f", str(text_file)]
        result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        detail = result.stderr.strip() or "unknown error"
        raise NarrateError(f"the local voice failed on {text_file.name!r}: {detail}")


def synthesize_local_engine(
    text: str,
    out_wav: Path,
    voice: str | None,
    speed: int,
    model_path: str | None,
    voices_path: str | None,
) -> None:
    try:
        engine_module = importlib.import_module("kokoro_onnx")
        numpy = importlib.import_module("numpy")
    except ImportError as exc:
        raise NarrateError(
            "the local neural engine is not importable here; use --engine espeak "
            "or pass --narration <file>"
        ) from exc
    if not model_path or not voices_path:
        raise NarrateError(
            "the local engine needs --engine-model and --engine-voices file "
            "paths (see the engine setup docs)"
        )
    engine = engine_module.KokoroOnnx(model_path, voices_path)
    samples, sample_rate = engine.create(
        text, voice=voice or "af_heart", speed=max(0.5, speed / DEFAULT_SPEED)
    )
    pcm = (numpy.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
    _write_pcm_wav(out_wav, pcm.tobytes(), int(sample_rate))


def resolve_engine(requested: str, narration: Path | None) -> str:
    """Pick the voice: provided audio first, then local engines."""
    if narration is not None or requested == "provided":
        if narration is None:
            raise NarrateError("--engine provided needs --narration <file>")
        if not narration.is_file():
            raise NarrateError(f"the narration file does not exist: {narration}")
        return "provided"
    if requested in ("auto", "local") and local_engine_importable():
        return "local"
    if requested == "local":
        raise NarrateError(
            "the local neural engine is not importable here; use --engine espeak "
            "or --narration <file>"
        )
    if requested in ("auto", "espeak") and espeak_path():
        return "espeak"
    if requested == "espeak":
        raise NarrateError(
            "espeak-ng is not installed; install it or pass --narration <file>"
        )
    raise NarrateError(
        "no voice engine available; install espeak-ng, import a local neural "
        "engine, or pass --narration <file> with audio from any service"
    )


def _convert_to_pcm(src: Path, dst: Path) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise NarrateError(
            f"{src} is not PCM wav and ffmpeg is missing; install ffmpeg or "
            "supply a mono 16-bit wav"
        )
    result = subprocess.run(
        [
            ffmpeg,
            "-y",
            "-v",
            "error",
            "-i",
            str(src),
            "-ar",
            str(SAMPLE_RATE),
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(dst),
        ],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise NarrateError(f"ffmpeg could not convert {src}: {result.stderr.strip()}")


def read_provided_track(
    sentences: list[dict],
    out_dir: Path,
    narration: Path,
) -> tuple[bytes, int]:
    """Read a user-supplied narration file into PCM, converting through FFmpeg.

    A paid or cloud voice enters the skill only through this seam: the skill
    times and mixes the file and never reads, stores or embeds a credential.
    """
    pcm_path = narration
    if narration.suffix.lower() != ".wav":
        pcm_path = out_dir / "narration_source_pcm.wav"
        _convert_to_pcm(narration, pcm_path)
    else:
        try:
            _read_pcm_wav(narration)
        except NarrateError:
            pcm_path = out_dir / "narration_source_pcm.wav"
            _convert_to_pcm(narration, pcm_path)
    pcm, sample_rate = _read_pcm_wav(pcm_path)
    return pcm, sample_rate


def spans_for_provided(
    sentences: list[dict], track_pcm: bytes, sample_rate: int
) -> list[tuple[float, float]]:
    """Allocate spans over a supplied track by each sentence's syllable weight."""
    total = len(track_pcm) / (2 * sample_rate)
    weights = [
        float(sum(count_syllables(token) for token in split_tokens(s["text"])))
        for s in sentences
    ]
    return allocate_span(weights, 0.0, total)


def measured_spans(
    sentences: list[dict], out_dir: Path, gap: float
) -> tuple[list[tuple[float, float]], bytes, int]:
    """Read each synthesized sentence wav and lay out measured spans."""
    spans: list[tuple[float, float]] = []
    cursor = 0.0
    sample_rate = SAMPLE_RATE
    chunks: list[bytes] = []
    sentence_dir = out_dir / "sentences"
    for index, _sentence in enumerate(sentences):
        out_wav = sentence_dir / f"s{index:03d}.wav"
        pcm, rate = _read_pcm_wav(out_wav)
        duration = len(pcm) / (2 * rate)
        spans.append((cursor, cursor + duration))
        cursor += duration + gap
        chunks.append(pcm)
        if index == 0:
            sample_rate = rate
    gap_pcm = b"\x00" * (int(gap * sample_rate) * 2)
    return spans, gap_pcm.join(chunks), sample_rate


def init_script(topic: str, out_path: Path) -> dict:
    """Write the beat-skeleton script the person edits into real narration."""
    topic = topic.strip()
    if not topic:
        raise NarrateError("--init needs a non-empty --topic")
    script = {
        "topic": topic,
        "voice": None,
        "speed": DEFAULT_SPEED,
        "sentences": [
            {"beat": beat, "text": template.format(topic=topic)}
            for beat, template in BEAT_SKELETON
        ],
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(script, indent=2) + "\n", encoding="utf-8")
    return script


SCENE_KINDS = (
    "title",
    "diagram",
    "code",
    "stat",
    "chain",
    "terminal",
    "quote",
    "endcard",
    "canopy",
)

README_NAME = "README.md"
TOKEN_VAR = re.compile(r"^\s*(--[\w-]+)\s*:\s*([^;]+);\s*$")
SPEC_ROW = re.compile(r"^\|\s*`[A-Z][A-Z0-9_-]*`")
INSTALL_PATTERNS = (
    re.compile(r"\b(pip install [\w.\-\[\]]+)"),
    re.compile(r"\b(uv add [\w.\-]+)"),
    re.compile(r"\b(npm install [\w.\-/@]+)"),
)


def repo_readme_lead(repo: Path) -> str:
    """The first prose paragraph of the repository README, as one sentence."""
    readme = repo / README_NAME
    if not readme.is_file():
        raise NarrateError(f"the repository has no {README_NAME}: {repo}")
    for line in readme.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if (
            not stripped
            or stripped.startswith(("#", "!", "-", "*", ">", "<", "[", "|", "`"))
            or stripped.startswith("![")
        ):
            continue
        sentence = re.split(r"(?<=[.!?])\s+", stripped)[0]
        if len(sentence.split()) >= 4:
            return sentence
    raise NarrateError(f"{README_NAME} holds no prose lead to scaffold from")


def repo_architecture_svg(repo: Path) -> str | None:
    """The repository architecture SVG as a repo-relative path, when one exists."""
    candidates = sorted(
        path
        for path in repo.rglob("*.svg")
        if ".git" not in path.parts and path.suffix == ".svg"
    )
    preferred = [
        path
        for path in candidates
        if re.search(r"(architecture|diagram)", path.stem, re.IGNORECASE)
    ]
    pool = preferred or candidates
    for path in pool:
        if any(part in ("docs", "images", "assets") for part in path.parts):
            return path.relative_to(repo).as_posix()
    return pool[0].relative_to(repo).as_posix() if pool else None


def repo_spec_counts(repo: Path) -> dict:
    """Live row counts per spec family, read from the committed spec tree."""
    families: list[dict] = []
    specs_dir = repo / "specs"
    if specs_dir.is_dir():
        for family in sorted(specs_dir.iterdir()):
            requirements = family / "requirements.md"
            if not family.is_dir() or not requirements.is_file():
                continue
            rows = sum(
                1
                for line in requirements.read_text(encoding="utf-8").splitlines()
                if SPEC_ROW.match(line)
            )
            if rows:
                families.append({"family": family.name, "rows": rows})
    return {
        "families": families,
        "total_rows": sum(item["rows"] for item in families),
    }


def repo_install_command(repo: Path) -> str | None:
    """The install command the README names, when it names one."""
    readme = repo / README_NAME
    if not readme.is_file():
        return None
    text = readme.read_text(encoding="utf-8")
    for pattern in INSTALL_PATTERNS:
        match = pattern.search(text)
        if match:
            return match.group(1).strip()
    return None


def design_tokens(package_dir: Path) -> dict:
    """The CSS custom properties the installed design-token package publishes.

    The caller names the package path of the installed design-token package;
    this reads its ``tokens.css`` and returns the ``:root`` variables the
    repository scene page sets on the document root. Theme overrides such as
    a ``.dark`` block are the caller's choice to apply, never part of the
    default the page paints. The skill vendors no
    copy of the tokens, so the package stays the single source of truth.
    """
    css_path = package_dir / "tokens.css"
    if not css_path.is_file():
        raise NarrateError(
            f"MISSING_TOKENS: the design-token package holds no tokens.css: "
            f"{package_dir}"
        )
    tokens: dict = {}
    in_root = False
    for line in css_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not in_root:
            if stripped.startswith(":root"):
                in_root = True
            continue
        if stripped == "}":
            break
        match = TOKEN_VAR.match(line)
        if match:
            tokens[match.group(1)] = match.group(2).strip()
    if not tokens:
        raise NarrateError(
            f"MISSING_TOKENS: tokens.css publishes no custom properties: {css_path}"
        )
    return tokens


def usecase_chain(catalogue: Path, want: str) -> dict:
    """One hop chain of the catalogue question that walks ``want``.

    Reads the markdown hop table of the first question whose chain contains
    the wanted node, and keeps its first five hops in order.
    """
    if not catalogue.is_file():
        raise NarrateError(f"the use-case catalogue file does not exist: {catalogue}")
    text = catalogue.read_text(encoding="utf-8")
    blocks = re.split(r"(?m)^## ", text)
    for block in blocks[1:]:
        title = block.splitlines()[0].strip()
        question_id = title.split("—")[0].strip()
        hops = []
        for line in block.splitlines():
            cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
            if len(cells) >= 5 and re.fullmatch(r"\d+", cells[0]):
                node = cells[1].strip("`")
                hops.append(
                    {
                        "node": node,
                        "class": cells[2].strip("`"),
                        "join": cells[4].split("·")[0].strip(),
                    }
                )
        if hops and any(hop["node"] == want for hop in hops):
            return {
                "question": question_id,
                "title": title.split("—", 1)[1].strip() if "—" in title else title,
                "hops": hops[:5],
            }
    raise NarrateError(
        f"the catalogue question walking {want!r} was not found in {catalogue}"
    )


def repository_script(
    repo: Path, usecases: Path | None = None, want: str | None = None
) -> dict:
    """Scaffold a varied repository script from the repository itself.

    Every sentence declares the scene that paints it: the README lead, the
    architecture SVG, the spec family counts, one use-case chain, an install
    command and the end card, so the scaffold is varied by construction.
    """
    name = repo.resolve().name
    lead = repo_readme_lead(repo)
    sentences: list[dict] = [
        {
            "beat": "title",
            "source": README_NAME,
            "text": f"Meet {name}. {lead}",
            "scene": {"kind": "title", "ref": "repo"},
        },
    ]
    svg = repo_architecture_svg(repo)
    if svg:
        sentences.append(
            {
                "beat": "diagram",
                "source": svg,
                "text": f"The architecture diagram lives in the repository docs: {svg}.",
                "scene": {"kind": "diagram", "ref": svg},
            }
        )
    counts = repo_spec_counts(repo)
    if counts["families"]:
        top = max(counts["families"], key=lambda item: item["rows"])
        sentences.append(
            {
                "beat": "stat",
                "source": "specs",
                "text": (
                    f"The spec tree holds {counts['total_rows']} rows across "
                    f"{len(counts['families'])} families; {top['family']} holds {top['rows']}."
                ),
                "scene": {"kind": "stat", "ref": "specs"},
            }
        )
    if usecases is not None:
        chain = usecase_chain(usecases, want or name)
        sentences.append(
            {
                "beat": "chain",
                "source": str(usecases),
                "text": f"One catalogue question walks the hops: {chain['title']}.",
                "scene": {"kind": "chain", "ref": f"catalogue:{chain['question']}"},
            }
        )
    install = repo_install_command(repo)
    if install:
        sentences.append(
            {
                "beat": "terminal",
                "source": README_NAME,
                "text": f"Start with one command: {install}.",
                "scene": {"kind": "terminal", "ref": install},
            }
        )
    sentences.append(
        {
            "beat": "endcard",
            "source": README_NAME,
            "text": "Pages, Canopy and the org page link every hop back home.",
            "scene": {"kind": "endcard", "ref": "links"},
        }
    )
    return {
        "style": "repository",
        "topic": f"{name} repository video",
        "voice": None,
        "speed": DEFAULT_SPEED,
        "sentences": sentences,
    }


def load_script(path: Path) -> dict:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise NarrateError(f"the script file is unreadable: {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise NarrateError("the script file must be a JSON object")
    return raw


def run(args: argparse.Namespace) -> int:
    if args.init:
        if not args.out:
            raise NarrateError("--init needs --out <script.json>")
        style = str(getattr(args, "style", "topic") or "topic")
        if style == "repository":
            if not args.repo:
                raise NarrateError("--init --style repository needs --repo <path>")
            if args.topic:
                raise NarrateError(
                    "--topic names the topic style; drop it for --style repository"
                )
            usecases = Path(args.usecases) if args.usecases else None
            script = repository_script(Path(args.repo), usecases, args.want)
            out_path = Path(args.out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(script, indent=2) + "\n", encoding="utf-8")
        else:
            init_script(args.topic or "", Path(args.out))
        print(f"script scaffold -> {args.out}", file=sys.stderr)
        return 0
    if not args.script:
        raise NarrateError("this run needs --script <script.json>")
    if not args.topic and args.out:
        raise NarrateError("--topic is only used with --init")
    script = load_script(Path(args.script))
    style = str(script.get("style") or "topic")
    sentences = normalize_sentences(
        script.get("sentences"), require_scene=style == "repository"
    )
    gap = float(args.gap)
    if gap < 0 or gap > 2:
        raise NarrateError("--gap must be between 0 and 2 seconds")
    speed = int(script.get("speed") or args.speed)
    if not 80 <= speed <= 260:
        raise NarrateError("--speed must be between 80 and 260 words per minute")
    voice = script.get("voice") or args.voice
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    narration = Path(args.narration) if args.narration else None
    engine = resolve_engine(args.engine, narration)

    if engine == "provided":
        pcm, sample_rate = read_provided_track(sentences, out_dir, narration)
        spans = spans_for_provided(sentences, pcm, sample_rate)
    else:
        for index, sentence in enumerate(sentences):
            out_wav = out_dir / "sentences" / f"s{index:03d}.wav"
            out_wav.parent.mkdir(parents=True, exist_ok=True)
            if engine == "espeak":
                synthesize_espeak(sentence["text"], out_wav, voice, speed)
            else:
                synthesize_local_engine(
                    sentence["text"],
                    out_wav,
                    voice,
                    speed,
                    args.engine_model,
                    args.engine_voices,
                )
            print(f"synthesized sentence {index + 1}/{len(sentences)}", file=sys.stderr)
        spans, pcm, sample_rate = measured_spans(sentences, out_dir, gap)

    beats = build_beats(sentences, spans)
    beats["engine"] = engine
    beats["gap"] = gap
    narration_path = out_dir / "narration.wav"
    _write_pcm_wav(narration_path, pcm, sample_rate)
    beats_path = out_dir / "beats.json"
    beats_path.write_text(json.dumps(beats, indent=2) + "\n", encoding="utf-8")
    print(f"narration -> {narration_path} ({beats['duration']}s)", file=sys.stderr)
    print(f"beats -> {beats_path}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--init", action="store_true", help="write a beat-skeleton script and exit"
    )
    parser.add_argument(
        "--style",
        default="topic",
        choices=["topic", "repository"],
        help="script style for --init: topic skeleton or repository scaffold",
    )
    parser.add_argument("--repo", help="repository path for --init --style repository")
    parser.add_argument(
        "--usecases", help="use-case catalogue questions file for the chain scene"
    )
    parser.add_argument("--want", help="the node the use-case chain must walk")
    parser.add_argument("--topic", help="the what-if topic for --init")
    parser.add_argument("--out", help="script.json path for --init")
    parser.add_argument("--script", help="the narration script JSON")
    parser.add_argument("--out-dir", help="output folder for audio and beats")
    parser.add_argument("--narration", help="a narration audio file from any service")
    parser.add_argument(
        "--engine", default="auto", choices=["auto", "provided", "local", "espeak"]
    )
    parser.add_argument("--voice", help="engine voice name")
    parser.add_argument(
        "--speed",
        type=int,
        default=DEFAULT_SPEED,
        help="target words per minute (80-260)",
    )
    parser.add_argument(
        "--gap",
        type=float,
        default=DEFAULT_GAP,
        help="breath gap between sentences in seconds",
    )
    parser.add_argument(
        "--engine-model", help="local engine model file for --engine local"
    )
    parser.add_argument(
        "--engine-voices", help="local engine voices file for --engine local"
    )
    args = parser.parse_args(argv)
    try:
        return run(args)
    except NarrateError as exc:
        print(f"narrate: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
