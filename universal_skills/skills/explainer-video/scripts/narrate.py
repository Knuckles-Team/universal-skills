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


def validate_note(note: object, index: int) -> dict | None:
    """Validate one sentence's term note (R050): the quiet on-screen helper.

    A note maps each term it defines to the one plain line that defines it;
    a note that is not a map of non-empty terms and lines refuses the script.
    """
    if note is None:
        return None
    if not isinstance(note, dict):
        raise NarrateError(
            f"sentence {index} declares a note that is not a map of term to "
            "plain line"
        )
    validated: dict[str, str] = {}
    for term, line in note.items():
        term_text = str(term).strip()
        line_text = str(line).strip()
        if not term_text or not line_text:
            raise NarrateError(
                f"sentence {index} declares a note entry without a term or a "
                "plain line"
            )
        validated[term_text] = line_text
    return validated or None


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
            note = validate_note(item.get("note"), index)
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
        if note is not None:
            entry["note"] = note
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
    validated = {"kind": kind, "ref": ref.strip()}
    # The parts of a persisted visual the sentence talks through (R019): the
    # beat table carries them so the scene re-frames and the connectors draw
    # as the narration reaches each area.
    light = scene.get("light")
    if light is not None:
        if (
            not isinstance(light, list)
            or not all(isinstance(item, str) and item.strip() for item in light)
        ):
            raise NarrateError(
                f"sentence {index} declares a scene light that is not a list "
                "of labels"
            )
        validated["light"] = [item.strip() for item in light]
    # R049: a diagram sentence may declare a detail sheet — the deep-dive
    # diagram the camera zooms into for the part it names. The detail is a
    # leaf ref to one SVG, so a zoom never nests past two levels; a detail
    # that is not a non-empty string refuses.
    detail = scene.get("detail")
    if detail is not None:
        if not isinstance(detail, str) or not detail.strip():
            raise NarrateError(
                f"sentence {index} declares a scene detail deeper than the "
                "two zoom levels (ZOOM_DEPTH_EXCEEDED): the detail must be a "
                "leaf ref string, never a nested scene"
            )
        validated["detail"] = detail.strip()
    return validated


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
        # R050: the note rides the beat so the template paints the quiet
        # on-screen helper while the sentence that speaks the term plays.
        if sentence.get("note") is not None:
            entry["note"] = sentence["note"]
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


def engine_class(engine_module: object) -> object:
    """The constructor the installed engine package publishes.

    The local engine package has published its engine class under more than
    one name across releases; the seam resolves whichever name the
    importable module carries, so the documented local engine runs against
    the installed package instead of failing on a class name it never
    published.
    """
    for name in ("KokoroOnnx", "Kokoro"):
        published = getattr(engine_module, name, None)
        if published is not None:
            return published
    raise NarrateError(
        "the local neural engine module publishes no engine class; use "
        "--engine espeak or pass --narration <file>"
    )


# The phonemizer reads a repository's name as its spelling suggests: "Medulla"
# comes out meh-DUL-luh. The map corrects the phonemes the local engine speaks
# while every on-screen string keeps its authored spelling (R037): meh-DOO-luh
# is m EH d UH l uh with the stress on the second syllable.
PRONUNCIATION_PHONEMES: dict[str, str] = {
    "mˈɛdʌlə": "mɛdˈuːlə",
    # Before a following "r" word espeak re-colours the closing vowel of
    # "Medulla" (mˈɛdʌlɚ in "Medulla remembers"); correct it the same way.
    "mˈɛdʌlɚ": "mɛdˈuːlə",
    # The phonemizer reads a bare "UQL" as the word "uckel"; spell it out as
    # letters (yoo-kyoo-ell), which is the form it uses once UQL sits inside a
    # sentence, so the acronym is never spoken as a word.
    "ˈʌkəl": "jˌuːkjˌuːˈɛl",
    # The phonemizer reads "lives" as the noun's sound (LYVZ); the narration
    # uses the verb — memory lives, facts live — so the map keeps the living
    # sound (LIVZ) the authors mean.
    "lˈaɪvz": "lˈɪvz",
    # "Axil" is spoken as the axle it is named for, not with the short -il.
    "ˈæksɪl": "ˈæksəl",
    # "Tuig" is spoken as the twig it sounds like.
    "tˈuːɪɡ": "tˈwɪɡ",
    # "Arbora" carries its stress on the middle syllable — Ar-BORE-ah — while
    # the phonemizer stresses the opening; before a following "r" word the
    # closing vowel colours to ɚ (as with Medulla), corrected the same way.
    "ˈɑːɹbɔːɹə": "ˌɑːɹbˈɔːɹə",
    "ˈɑːɹbɔːɹɚ": "ˌɑːɹbˈɔːɹə",
    # "Meristem" ends in the clear -stem the authors say, never a schwa.
    "mˈɛɹɪstəm": "mˈɛɹɪstɛm",
    # "Provenance" is spoken PRAH-vuh-nuns, the authors' hearing; the
    # phonemizer's first vowel comes out as the "prood" of "proof".
    "pɹˈuːvnəns": "pɹˈɑːvnəns",
    # "dedup" is spoken DEE-DOOP, two full vowels, never the short
    # "dih-DUP" the phonemizer defaults to.
    "dᵻdˈʌp": "ˈdiːduːp",
    # "Knuckles" carries the authors' stress on the opening syllable; the
    # anchor keeps the cluster crisp in fast speech.
    "nˈʌkəlz": "ˈnʌkəlz",
    # "Scion" is spoken SIGH-on, the authors' hearing; the phonemizer's
    # closing vowel comes out as the schwa of "sigh-un".
    "sˈaɪən": "sˈaɪˌɑn",
}


def apply_pronunciation(phonemes: str) -> str:
    """The phonemes the voice speaks: authored spelling, authored pronunciation."""
    # Longest key first: a short correction must never fire inside a longer
    # word — the UQL letters "ˈʌkəl" sit inside "nˈʌkəlz" (knuckles), and
    # firing first would spell the platform's name as its own letters.
    for spoken, corrected in sorted(
        PRONUNCIATION_PHONEMES.items(), key=lambda item: -len(item[0])
    ):
        phonemes = phonemes.replace(spoken, corrected)
    return phonemes


# R037: an uppercase acronym is spelled as its letters, never as a word, so
# the voice says R-A-M while the caption reads RAM.
SPOKEN_ACRONYMS = ("RAM", "SDK")


def expand_acronyms(text: str) -> str:
    """The text the phonemizer reads: declared acronyms as dotted letters.

    The phonemizer reads spaced capitals inconsistently ("R A M" puts a schwa
    where the letter A belongs); dotted initials ("R. A. M.") spell every
    letter by its name, which is how the authors hear the acronym.
    """
    for acronym in SPOKEN_ACRONYMS:
        text = re.sub(rf"\b{acronym}\b", ". ".join(acronym) + ".", text)
    return text


def synthesize_with_engine(engine, text: str, voice: str | None, speed: int):
    """The engine speaks corrected phonemes (R037): phonemize the text,
    apply the pronunciation map, synthesize the corrected phonemes. The
    on-screen strings never pass through here — they keep their spelling."""
    phonemes = apply_pronunciation(
        engine.tokenizer.phonemize(expand_acronyms(text), "en-us")
    )
    return engine.create(
        phonemes,
        voice=voice or "af_heart",
        speed=max(0.5, speed / DEFAULT_SPEED),
        is_phonemes=True,
    )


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
    engine = engine_class(engine_module)(model_path, voices_path)
    samples, sample_rate = synthesize_with_engine(engine, text, voice, speed)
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
BLOCK_START = re.compile(r"^([.#:][A-Za-z0-9_-]+)\s*\{$")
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


def design_tokens(package_dir: Path, theme: str = "light") -> dict:
    """The CSS custom properties the installed design-token package publishes.

    The caller names the package path of the installed design-token package;
    this reads its ``tokens.css`` and returns the variables the repository
    scene page sets on the document root: the ``:root`` face, or — when the
    repository declares ``"theme": "dark"`` (R041) — the ``.dark`` overrides
    merged over that base. The skill vendors no
    copy of the tokens, so the package stays the single source of truth.
    """
    css_path = package_dir / "tokens.css"
    if not css_path.is_file():
        raise NarrateError(
            f"MISSING_TOKENS: the design-token package holds no tokens.css: "
            f"{package_dir}"
        )
    blocks: dict[str, dict] = {}
    current: str | None = None
    for line in css_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if current is None:
            start = BLOCK_START.match(stripped)
            if start:
                current = start.group(1)
                blocks[current] = {}
            continue
        if stripped == "}":
            current = None
            continue
        match = TOKEN_VAR.match(line)
        if match:
            blocks[current][match.group(1)] = match.group(2).strip()
    tokens = blocks.get(":root") or {}
    if not tokens:
        raise NarrateError(
            f"MISSING_TOKENS: tokens.css publishes no custom properties: {css_path}"
        )
    if theme == "dark":
        dark = blocks.get(".dark")
        if dark is None:
            raise NarrateError(
                f"MISSING_TOKENS: the repository declares the dark face but "
                f"tokens.css publishes no .dark block: {css_path}"
            )
        tokens = {**tokens, **dark}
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


LOCAL_PATH = re.compile(
    r"(?<![\w.])(?:/(?:home|Users|var|tmp|usr|opt|etc|srv|root|private|proc"
    r"|sys|run|dev|mnt|media)/|\.{1,2}/)[\w.-]+(?:/[\w.-]+)+/?"
)


def redact_local_paths(text: str) -> str:
    """Mask host path runs in captured output so the frame stays public.

    A terminal command prints where its packages live: a host root such as
    ``/var`` or ``/tmp`` or a ``./`` traversal. The frame carries no host
    path, so every such run is replaced by its last segment — the part that
    says what the path holds — and the public remainder of the line stays.
    """

    def replace(match: re.Match) -> str:
        run = match.group(0)
        segments = [part for part in run.split("/") if part]
        return segments[-1] if segments else "<path>"

    return LOCAL_PATH.sub(replace, text)


CONTRACT_TOOLS = re.compile(r'tools=\(([^)]*)\)')
TOOL_NAME = re.compile(r'"([A-Za-z_][A-Za-z0-9_]*)"')


def repo_tool_count(repo: Path) -> int | None:
    """Distinct tools the connector contract declares, when one is committed."""
    contract = repo / "connector_contracts.py"
    if not contract.is_file():
        for candidate in sorted(repo.rglob("connector_contracts.py")):
            if ".git" not in candidate.parts:
                contract = candidate
                break
    if not contract.is_file():
        return None
    names: set[str] = set()
    text = contract.read_text(encoding="utf-8")
    for group in CONTRACT_TOOLS.finditer(text):
        names.update(TOOL_NAME.findall(group.group(1)))
    return len(names) if names else None


NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "ten": 10, "eleven": 11,
    "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
    "twenty": 20,
}
TOOL_CLAIM = re.compile(
    r"\b(\d+|(?:twenty|thirty|forty|fifty)(?:-|\s)(?:one|two|three|four|five|"
    r"six|seven|eight|nine)?)\b(?:-\w+)?\s+(?:read-only\s+)?tools\b",
    re.IGNORECASE,
)


def claim_number(word: str) -> int | None:
    """The number a spoken claim states: digits or the word it is written in."""
    token = word.lower().replace(" ", "-")
    if token.isdigit():
        return int(token)
    parts = token.split("-")
    if parts[0] not in NUMBER_WORDS:
        return None
    total = NUMBER_WORDS[parts[0]]
    if len(parts) > 1:
        if parts[1] not in NUMBER_WORDS:
            return None
        total += NUMBER_WORDS[parts[1]]
    return total


STOPWORDS = frozenset(
    """a an the this that these those and or but if then else when where while
    what which who whom whose why how all any both each few more most other
    some such only own same than too very just also there here as at by in of
    on to up out off over under again it its is am be do does did done so no
    nor not may might can could will would shall should has have had was were
    been being you your they them their i me my we our he she his her from
    into onto with without within about above below for one two three""".split()
)


def tokens_of(text: str) -> set[str]:
    """Lowercase word tokens, plural-stripped, for the grounding scores.

    Stopwords never ground a match: a narration that shares only "the" with a
    symbol names nothing, and the grounding rules refuse instead of painting
    a coincidental match.
    """
    tokens = {
        part.lower().rstrip("s")
        for part in re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text)
        if len(part) > 1
    }
    return {token for token in tokens if token and token not in STOPWORDS}


PY_DEF = re.compile(r"^(?P<indent>[ ]*)(?:async )?def (?P<name>[A-Za-z_]\w*)\(")
PY_CLASS = re.compile(r"^([ ]*)class (?P<name>[A-Za-z_]\w*)\b")
RUST_PUB = re.compile(r"^\s*pub (?:async )?fn (?P<name>\w+)")
RUST_PUB_TYPE = re.compile(r"^\s*pub (?:struct|enum) (?P<name>\w+)")


def _signature_end(lines: list[str], index: int) -> int:
    """The first line after a definition's signature, spanning its parens.

    A signature may run over many lines: the probe for the docstring starts
    past the closing paren, not on the line after the ``def``.
    """
    depth = 0
    offset = index
    while offset < len(lines):
        depth += lines[offset].count("(") - lines[offset].count(")")
        offset += 1
        if depth <= 0:
            break
    return offset


def _docstring_after(lines: list[str], index: int) -> str:
    """The docstring a definition opens with, or the empty string."""
    start = _signature_end(lines, index)
    for offset in range(start, min(start + 3, len(lines))):
        stripped = lines[offset].strip()
        if stripped.startswith(('"""', "'''")):
            body = [stripped]
            quote = stripped[:3]
            if stripped.count(quote) == 1:
                offset_offset = offset + 1
                while offset_offset < len(lines):
                    body.append(lines[offset_offset].strip())
                    if quote in lines[offset_offset]:
                        break
                    offset_offset += 1
            return " ".join(body)
        if stripped:
            break
    return ""


def _rust_docstring_before(lines: list[str], index: int) -> str:
    """The ``///`` lines a Rust item carries above it."""
    body: list[str] = []
    offset = index - 1
    while offset >= 0 and lines[offset].strip().startswith("///"):
        body.insert(0, lines[offset].strip()[3:].strip())
        offset -= 1
    return " ".join(body)


def select_code_excerpt(repo: Path, ref: str, narration: str) -> dict:
    """The code window a narration sentence names: a public symbol's body.

    The excerpt rule: a public function or type with a docstring the
    narration sentence names, at most eighteen lines, the definition line
    highlighted. A markdown reference keeps its named span. A narration
    that names no public symbol refuses instead of painting boilerplate.
    """
    path, _, span = ref.partition("#")
    target = repo / path
    if not target.is_file():
        raise NarrateError(f"the code scene names a file that does not exist: {path}")
    lines = target.read_text(encoding="utf-8").splitlines()
    language = LANG_BY_EXT.get(target.suffix, "text")
    if language == "markdown":
        window = lines
        if span:
            low, _, high = span.removeprefix("L").partition("-L")
            window = lines[int(low) - 1 : int(high)]
        window = window[:18]
        return {
            "filename": path,
            "language": language,
            "lines": window,
            "focus": 0,
            "symbol": "",
        }
    wanted = tokens_of(narration)
    best: tuple[int, int, str] | None = None
    for index, line in enumerate(lines):
        match = PY_DEF.match(line) or PY_CLASS.match(line)
        if match is None and language == "rust":
            match = RUST_PUB.match(line) or RUST_PUB_TYPE.match(line)
        if match is None:
            continue
        name = match.group("name")
        if name.startswith("_"):
            continue
        docstring = (
            _docstring_after(lines, index)
            if language == "python"
            else _rust_docstring_before(lines, index)
        )
        if not docstring:
            continue
        score = len(wanted & tokens_of(name.replace("_", " "))) * 2
        score += len(wanted & tokens_of(docstring))
        if score > 0 and (best is None or score > best[0]):
            best = (score, index, name)
    if best is None:
        raise NarrateError(
            f"the narration names no public symbol with a docstring in {path}; "
            "reword the sentence or point the scene at a documented symbol"
        )
    _score, index, name = best
    start = index
    if language == "rust":
        # The doc comment a Rust item carries above it is part of the symbol:
        # the window opens on the first doc line and the focus stays on the
        # definition line inside the window.
        while start > 0 and lines[start - 1].strip().startswith("///"):
            start -= 1
    return {
        "filename": path,
        "language": language,
        "lines": lines[start : start + 18],
        "focus": index - start,
        "symbol": name,
    }


LANG_BY_EXT = {
    ".md": "markdown",
    ".py": "python",
    ".rs": "rust",
    ".ts": "typescript",
    ".sql": "sql",
    ".toml": "toml",
    ".yml": "yaml",
    ".yaml": "yaml",
}


SVG_TEXT = re.compile(r"<text[^>]*>([^<]*)</text>")


def svg_focus_labels(svg_text: str, narration: str) -> list[str]:
    """The diagram labels the narration sentence names, in document order.

    The diagram scene pans and zooms to the part the narration names; these
    are the text nodes whose words the sentence shares, so the zoom lands
    on what is spoken instead of the whole sheet.
    """
    wanted = tokens_of(narration)
    labels: list[str] = []
    for match in SVG_TEXT.finditer(svg_text):
        label = match.group(1).strip()
        if not label:
            continue
        if wanted & tokens_of(label):
            labels.append(label)
    return labels[:6]


def svg_light_labels(svg_text: str, light: list[str]) -> list[str]:
    """The declared light labels the SVG paints as exact text nodes (R019).

    A sentence names the parts of a persisted visual it talks through; when
    those names are text nodes of the sheet, the zoom lands on exactly the
    parts spoken instead of the token-matched whole.
    """
    painted = {match.group(1).strip() for match in SVG_TEXT.finditer(svg_text)}
    return [label for label in light if label in painted]


# R044: the lazy terminators a committed source never carries. An unfinished
# list teaches the viewer nothing, so every set is named member by member.
LAZY_ENUMERATOR_PATTERN = re.compile(
    r"\b(?:and many more|and more|etc\.?|among others|and so on)\b",
    re.IGNORECASE,
)


def lazy_enumerator_findings(script: dict) -> list[str]:
    """Every lazy enumerator by sentence index (R044): the build names the
    sentence that pads its list instead of finishing it."""
    findings: list[str] = []
    for index, sentence in enumerate(script.get("sentences") or []):
        text = str(sentence.get("text") or "")
        match = LAZY_ENUMERATOR_PATTERN.search(text)
        if match is None:
            continue
        excerpt = (text[:48] + "...") if len(text) > 48 else text
        findings.append(
            f"LAZY_ENUMERATOR: sentence {index} ({excerpt!r}) lists lazily "
            f"with {match.group(0)!r}; name every member of the set"
        )
    return findings


# R046: the plain-language cues that turn a term into knowledge at first use.
PLAIN_CUES = ("means", "that is", "in other words", "simply", "in plain words")


def _diagram_acts(script: dict) -> list[list[dict]]:
    """The contiguous runs of sentences painting one diagram visual (R043)."""
    acts: list[list[dict]] = []
    current: list[dict] = []
    current_ref: str | None = None
    for sentence in script.get("sentences") or []:
        scene = sentence.get("scene") or {}
        if scene.get("kind") != "diagram":
            if current:
                acts.append(current)
                current = []
                current_ref = None
            continue
        ref = str(scene.get("ref") or "")
        if current and ref == current_ref:
            current.append(sentence)
        else:
            if current:
                acts.append(current)
            current = [sentence]
            current_ref = ref
    if current:
        acts.append(current)
    return acts


def _act_terms(act: list[dict]) -> list[str]:
    """The technical terms the act's sentences declare, in order."""
    terms: list[str] = []
    for sentence in act:
        for term in sentence.get("terms") or []:
            if term not in terms:
                terms.append(term)
    return terms


def summary_findings(script: dict) -> list[str]:
    """Every concept act without its marked closing summary (R045), and every
    summary that names none of the terms the act introduced: a deep dive
    leaves the viewer with a plain takeaway or the build refuses."""
    findings: list[str] = []
    for number, act in enumerate(_diagram_acts(script)):
        ref = str(act[0].get("scene", {}).get("ref") or "")
        last = act[-1]
        terms = _act_terms(act)
        if not last.get("summary"):
            findings.append(
                f"MISSING_ACT_SUMMARY: act {number} ({ref}) ends without a "
                "\"summary\": true sentence; close the deep dive with the "
                "plain takeaway"
            )
            continue
        spoken = str(last.get("text") or "").lower()
        missing = [term for term in terms if term.lower() not in spoken]
        if missing:
            findings.append(
                f"MISSING_ACT_SUMMARY: act {number} ({ref}) summary does not "
                "restate " + ", ".join(repr(term) for term in missing)
            )
    return findings


def term_onramp_findings(script: dict) -> list[str]:
    """Every declared term without its on-ramp (R046): within its act a term
    needs a plain-language sentence defining it at first use, so a viewer with
    no prior knowledge walks out knowing every term the film spoke."""
    findings: list[str] = []
    for number, act in enumerate(_diagram_acts(script)):
        ref = str(act[0].get("scene", {}).get("ref") or "")
        for term in _act_terms(act):
            lowered = term.lower()
            defined = any(
                not sentence.get("summary")
                and lowered in str(sentence.get("text") or "").lower()
                and any(cue in str(sentence.get("text") or "").lower() for cue in PLAIN_CUES)
                for sentence in act
            )
            if not defined:
                findings.append(
                    f"TERM_WITHOUT_ONRAMP: act {number} ({ref}) introduces "
                    f"{term!r} without a plain-language sentence defining it"
                )
    return findings


def term_helper_findings(script: dict) -> list[str]:
    """Every declared term without its helper (R050): a term the narration
    speaks carries a plain-language on-ramp or a quiet on-screen note, so
    every hard term is defined on the channel the viewer needs."""
    findings: list[str] = []
    sentences = script.get("sentences") or []
    terms: list[str] = []
    for sentence in sentences:
        for term in sentence.get("terms") or []:
            if term not in terms:
                terms.append(term)
    noted = {
        str(term).lower()
        for sentence in sentences
        for term in (sentence.get("note") or {})
    }
    for term in terms:
        lowered = term.lower()
        onramp = any(
            not sentence.get("summary")
            and lowered in str(sentence.get("text") or "").lower()
            and any(cue in str(sentence.get("text") or "").lower() for cue in PLAIN_CUES)
            for sentence in sentences
        )
        if not onramp and lowered not in noted:
            findings.append(
                f"TERM_WITHOUT_HELPER: the script introduces {term!r} without "
                "a plain-language on-ramp or an on-screen note; define the "
                "term in the narration or declare its note"
            )
    return findings


def video_claim_findings(repo: Path, manifest: dict) -> list[str]:
    """Every on-screen number checked against the repository at render time.

    A repository video states counts: the spec rows of the committed spec
    tree, the families behind them, the tools the connector contract
    declares. This reads the repository again and compares each number the
    manifest carries, so a claim the repository no longer supports refuses
    the build instead of reaching the frame.
    """
    findings: list[str] = []
    counts = repo_spec_counts(repo)
    families = {item["family"]: item["rows"] for item in counts["families"]}
    top = sorted(counts["families"], key=lambda item: item["rows"], reverse=True)
    for index, beat in enumerate(manifest.get("beats") or []):
        scene = beat.get("scene") if isinstance(beat.get("scene"), dict) else {}
        kind = scene.get("kind")
        data = scene.get("data") or {}
        where = f"scene {index} ({kind})"
        if kind == "stat":
            for stat in data.get("stats") or []:
                label = str(stat.get("label") or "")
                value = stat.get("value")
                if label == "spec rows" and value != counts["total_rows"]:
                    findings.append(
                        f"{where}: spec rows on screen {value!r} but the spec "
                        f"tree holds {counts['total_rows']}"
                    )
                elif label == "read-only tools":
                    declared = repo_tool_count(repo)
                    if declared is not None and value != declared:
                        findings.append(
                            f"{where}: tools on screen {value!r} but the "
                            f"connector contract declares {declared}"
                        )
                elif label in families and value != families[label]:
                    findings.append(
                        f"{where}: {label} on screen {value!r} but the spec "
                        f"tree holds {families[label]}"
                    )
        elif kind == "canopy":
            painted = {
                item.get("family"): item.get("rows")
                for item in (data.get("card") or {}).get("families") or []
            }
            for family, rows in list(painted.items())[:4]:
                if family in families and rows != families[family]:
                    findings.append(
                        f"{where}: {family} on screen {rows!r} but the spec "
                        f"tree holds {families[family]}"
                    )
        claim = TOOL_CLAIM.search(str(beat.get("text") or ""))
        if claim:
            stated = claim_number(claim.group(1))
            declared = repo_tool_count(repo)
            if stated is not None and declared is not None and stated != declared:
                findings.append(
                    f"{where}: narration states {stated} tools but the "
                    f"connector contract declares {declared}"
                )
    return findings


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
