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
import functools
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
CALM = 170.0  # words a minute that no sentence of a film may pass, pauses left out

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


def normalize_sentences(raw: object) -> list[dict]:
    """Accept ``["text", ...]`` or ``[{"text": ..., "id": ..., "shot": ...}, ...]``."""
    if not isinstance(raw, list) or not raw:
        raise NarrateError("the script needs a non-empty 'sentences' list")
    sentences: list[dict] = []
    for index, item in enumerate(raw):
        if isinstance(item, str):
            text, beat = item.strip(), None
        elif isinstance(item, dict):
            text = str(item.get("text") or "").strip()
            beat = str(item.get("beat") or "").strip() or None
        else:
            raise NarrateError(f"sentence {index} is neither a string nor an object")
        if not text:
            raise NarrateError(f"sentence {index} is empty")
        entry: dict = {"beat": beat, "text": text}
        if isinstance(item, dict):
            entry.update(validate_shot_fields(item, index))
        sentences.append(entry)
    return sentences


def validate_shot_fields(item: dict, index: int) -> dict:
    """The fields of a world film: the sentence's name, its shot, its pause.

    A scene binds its events to a word of a named sentence, so the name rides
    the beat table. ``pause`` is the silence after the sentence in seconds; it
    replaces the one fixed gap, because speech that always pauses alike tires.
    """
    fields: dict = {}
    for key in ("id", "shot"):
        value = item.get(key)
        if value is None:
            continue
        if not isinstance(value, str) or not value.strip():
            raise NarrateError(f"sentence {index} holds an empty {key!r}")
        fields[key] = value.strip()
    pause = item.get("pause")
    if pause is not None:
        if isinstance(pause, bool) or not isinstance(pause, (int, float)):
            raise NarrateError(f"sentence {index} holds a pause that is not a number")
        if not 0 <= pause <= 3:
            raise NarrateError(f"sentence {index} pauses outside 0 to 3 seconds")
        fields["pause"] = float(pause)
    return fields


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
        for key in ("id", "shot", "pause"):
            if sentence.get(key) is not None:
                entry[key] = sentence[key]
        table_sentences.append(entry)
    duration = table_sentences[-1]["end"] if table_sentences else 0.0
    return {
        "generated_by": "narrate.py",
        "duration": round(duration, 4),
        "sentences": table_sentences,
    }


def words_per_minute(text: str, seconds: float) -> float:
    return 60 * len(re.findall(r"[a-z0-9']+", text.lower())) / seconds if seconds > 0 else 0.0


def pace_findings(beats: dict) -> list[str]:
    """Every sentence is spoken calmly; an average would hide the hurried ones."""
    out = []
    for s in beats["sentences"]:
        pace = words_per_minute(s["text"], float(s["end"]) - float(s["start"]))
        if pace > CALM:
            out.append(f"TOO_FAST: {pace:.0f} words a minute, at most {CALM:.0f}: {s['text']!r}")
    return out


def speak_calmly(say, text: str, out_wav: Path, speed: int) -> None:
    """Say one sentence, and say it again more slowly while it passes the calm pace.

    A voice keeps its speed by sounds, so short words come out hurried. Who asks
    for more than the calm pace gets the speed that was asked for."""
    for _ in range(4):
        say(speed)
        with wave.open(str(out_wav), "rb") as spoken:
            pace = words_per_minute(text, spoken.getnframes() / spoken.getframerate())
        if speed > CALM or pace <= CALM - 2:
            return
        speed = max(80, int(speed * (CALM - 4) / pace))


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


def spoken_parts(text: str, spoken: dict[str, str]) -> list[tuple[str, str]]:
    """``(written or said, text)`` for each part of a sentence, cut at the names with a spoken form.

    A form is a respelling ("list monk") or, between slashes, the phonemes themselves.
    """
    if not spoken:
        return [("text", text)]
    names = "|".join(re.escape(n) for n in sorted(spoken, key=len, reverse=True))
    parts = []
    for part in re.split(rf"\b({names})\b", text):
        form = spoken.get(part)
        if form and len(form) > 2 and form[0] == form[-1] == "/":
            parts.append(("phonemes", form[1:-1]))
        elif (form or part).strip():
            parts.append(("text", form or part))
    return parts


def synthesize_with_engine(engine, text: str, voice: str | None, speed: int,
                           spoken: dict[str, str] | None = None):
    """The engine speaks corrected phonemes (R037): phonemize the text,
    apply the pronunciation map, synthesize the corrected phonemes. The
    on-screen strings never pass through here — they keep their spelling."""
    said = [
        part if kind == "phonemes" else apply_pronunciation(
            engine.tokenizer.phonemize(expand_acronyms(part), "en-us")
        ).strip()
        for kind, part in spoken_parts(text, spoken or {})
    ]
    phonemes = re.sub(r" (?=[,.;:!?])", "", " ".join(part for part in said if part))
    return engine.create(
        phonemes,
        voice=voice or "af_heart",
        speed=max(0.5, speed / DEFAULT_SPEED),
        is_phonemes=True,
    )


@functools.lru_cache(maxsize=1)
def load_engine(model_path: str, voices_path: str):
    """One engine for the whole script: loading it costs more than a sentence."""
    return engine_class(importlib.import_module("kokoro_onnx"))(model_path, voices_path)


def synthesize_local_engine(
    text: str,
    out_wav: Path,
    voice: str | None,
    speed: int,
    model_path: str | None,
    voices_path: str | None,
    spoken: dict[str, str] | None = None,
) -> None:
    try:
        importlib.import_module("kokoro_onnx")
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
    engine = load_engine(model_path, voices_path)
    samples, sample_rate = synthesize_with_engine(engine, text, voice, speed, spoken)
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
    for index, sentence in enumerate(sentences):
        out_wav = sentence_dir / f"s{index:03d}.wav"
        pcm, rate = _read_pcm_wav(out_wav)
        duration = len(pcm) / (2 * rate)
        spans.append((cursor, cursor + duration))
        if index == 0:
            sample_rate = rate
        pause = float(sentence.get("pause", gap))
        cursor += duration
        chunks.append(pcm)
        if index < len(sentences) - 1:
            silence = int(pause * sample_rate)
            cursor += silence / sample_rate
            chunks.append(b"\x00" * (silence * 2))
    return spans, b"".join(chunks), sample_rate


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
        init_script(args.topic or "", Path(args.out))
        print(f"script scaffold -> {args.out}", file=sys.stderr)
        return 0
    if not args.script:
        raise NarrateError("this run needs --script <script.json>")
    if not args.topic and args.out:
        raise NarrateError("--topic is only used with --init")
    script = load_script(Path(args.script))
    sentences = normalize_sentences(script.get("sentences"))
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
                # this voice takes no phonemes, so only a respelling reaches it
                forms = spoken_parts(sentence["text"], {
                    k: v for k, v in (script.get("spoken") or {}).items() if v[:1] != "/"})
                say = functools.partial(
                    synthesize_espeak, "".join(part for _, part in forms), out_wav, voice)
            else:
                say = functools.partial(
                    synthesize_local_engine,
                    sentence["text"],
                    out_wav,
                    voice,
                    model_path=args.engine_model,
                    voices_path=args.engine_voices,
                    spoken=script.get("spoken") or {},
                )
            speak_calmly(say, sentence["text"], out_wav, speed)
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
