#!/usr/bin/env python3
"""Deterministic audio mix for the explainer-video skill.

Paces the narration through a numeric-only filter chain, synthesizes a seeded
music bed with event foley, and mixes both through a limiter into one WAV.
The bed is a pure function of (duration, seed, bpm, events, sample rate): the
same arguments always give the same bytes.

Event kinds: ``whoosh``, ``thud``, ``chime``, ``riser``. Anything else is
refused by name. Tempo, gains and filter frequencies are validated numbers;
no user text is ever embedded in an FFmpeg filter expression.

Usage:
  python scripts/mix_audio.py --vo project/assets/narration.wav \
      --beats project/assets/beats.json --out project/assets/mix.wav
"""

from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import wave
import zlib
from pathlib import Path

EVENT_KINDS = ("whoosh", "thud", "chime", "riser")
BPM_RANGE = (60.0, 160.0)
RATE_RANGE = (8000, 96000)


class MixError(RuntimeError):
    """A refusal with a recovery hint for the person running the CLI."""


def pace_filter(gain_db: float, cut_hz: float, presence_hz: float) -> str:
    """Build the narration filter chain from validated numbers only.

    Trims silence from both ends, cuts rumble, lifts presence and limits
    peaks. Every value in the chain comes from a checked numeric argument,
    so no caller text can reach the FFmpeg filter parser.
    """
    for name, value, low, high in (
        ("--vo-gain", gain_db, -24.0, 24.0),
        ("--cut", cut_hz, 40.0, 400.0),
        ("--presence", presence_hz, 500.0, 12000.0),
    ):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise MixError(f"{name} must be a number, got {value!r}")
        if not low <= value <= high:
            raise MixError(f"{name}={value} is out of range {low}-{high}")
    return (
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-45dB,"
        "areverse,"
        f"highpass=f={cut_hz:.1f},"
        f"equalizer=f={presence_hz:.1f}:t=q:w=1200:g=3.0,"
        f"volume={gain_db:.1f}dB,"
        "alimiter=limit=0.95:level=false"
    )


def validate_event(events: object) -> list[dict]:
    """Normalize event records, refusing an unknown kind or a bad time."""
    if events is None:
        return []
    if not isinstance(events, list):
        raise MixError("--events must be a JSON list of {kind, t} records")
    out: list[dict] = []
    for index, item in enumerate(events):
        if not isinstance(item, dict):
            raise MixError(f"event {index} is not an object")
        kind = str(item.get("kind") or "")
        if kind not in EVENT_KINDS:
            raise MixError(
                f"event {index} kind {kind!r} is unknown; choose from {list(EVENT_KINDS)}"
            )
        t = item.get("t")
        if not isinstance(t, (int, float)) or isinstance(t, bool) or t < 0:
            raise MixError(f"event {index} time {t!r} must be a non-negative number")
        out.append({"kind": kind, "t": float(t)})
    return out


def _note_freq(semitones_from_a4: int) -> float:
    return 440.0 * (2.0 ** (semitones_from_a4 / 12.0))


def _chord_pad(t: float, rng_phase: float, chord_root: int, beat: float) -> float:
    """Slow-attack triad pad; ``chord_root`` is semitones from A4."""
    phase = (t % (4 * beat)) / (4 * beat)
    env = math.sin(math.pi * min(1.0, phase)) ** 0.5
    base = _note_freq(chord_root)
    value = 0.0
    for interval, weight in ((0, 1.0), (7, 0.6), (12, 0.4), (15, 0.3)):
        freq = base * (2.0 ** (interval / 12.0))
        value += weight * math.sin(2.0 * math.pi * freq * t + rng_phase)
    return 0.16 * env * value


def _mallet(freq: float, age: float, attack: float = 0.18) -> float:
    """One soft low mallet; the bed's only struck tone (R053).

    The register sits under the voice, the attack is slow and the tail
    long, so a beat lands as a soft undertone instead of the plingy
    piano key the old pluck struck. Like every layer it rises from
    silence, so no beat clicks (R047).
    """
    if age < 0:
        return 0.0
    ramp = min(1.0, age / attack) if attack > 0.0 else 1.0
    env = math.exp(-1.8 * age)
    return 0.09 * ramp * env * (
        math.sin(2.0 * math.pi * freq * age)
        + 0.25 * math.sin(2.0 * math.pi * freq * 2 * age)
    )


def _breeze(samples: int, sample_rate: int, rng: random.Random) -> list[float]:
    """A seeded, smoothed noise wash: the bed's wind-like undertone.

    One pass of seeded noise smoothed by a short moving average, so the
    layer carries only slow breath-like motion, and a very slow sine
    swells and eases the wash over half a minute. The gain stays far
    under the voice: nature's texture, never a melody (R053).
    """
    if samples <= 0:
        return []
    raw = [rng.uniform(-1.0, 1.0) for _ in range(samples)]
    window = max(1, int(sample_rate * 0.05))
    smoothed: list[float] = []
    running = 0.0
    for index, value in enumerate(raw):
        running += value
        if index >= window:
            running -= raw[index - window]
        smoothed.append(running / min(index + 1, window))
    phase = rng.uniform(0.0, 2.0 * math.pi)
    return [
        0.05
        * (0.5 + 0.5 * math.sin(2.0 * math.pi * 0.03 * (i / sample_rate) + phase))
        * value
        for i, value in enumerate(smoothed)
    ]


def _swell(freq: float, age: float) -> float:
    """One soft warm swell: a slow attack and a slow decay, a breath at an anchor.

    The swell rises over its first 0.6 seconds and eases away after, so a
    sentence or act start the build names as an anchor lands the music's
    breathing on the narration instead of running a fixed loop under it
    (R047).
    """
    if age < 0 or age > 3.0:
        return 0.0
    attack = min(1.0, age / 0.6)
    decay = math.exp(-1.2 * max(0.0, age - 0.6))
    return 0.10 * attack * decay * math.sin(2.0 * math.pi * freq * age)


def _foley(kind: str, age: float, rng: random.Random) -> float:
    """One event sample; ``age`` counts from the event time."""
    if kind == "whoosh":
        env = math.sin(math.pi * min(1.0, age / 0.7)) ** 1.5 if age < 0.7 else 0.0
        return 0.3 * env * rng.uniform(-1.0, 1.0)
    if kind == "thud":
        if age > 0.5:
            return 0.0
        freq = 70.0 - 40.0 * age
        return 0.5 * math.exp(-6.0 * age) * math.sin(2.0 * math.pi * freq * age)
    if kind == "chime":
        if age > 1.5:
            return 0.0
        base = _note_freq(12)
        env = math.exp(-2.5 * age)
        return 0.2 * env * (
            math.sin(2.0 * math.pi * base * age)
            + 0.5 * math.sin(2.0 * math.pi * base * 2.76 * age)
        )
    if kind == "riser":
        if age > 1.2:
            return 0.0
        env = (age / 1.2) ** 2
        return 0.18 * env * rng.uniform(-1.0, 1.0)
    raise MixError(f"event kind {kind!r} is unknown")


def _mallet_pattern(n_beats: int, rng: random.Random, density: float = 0.3) -> list[bool]:
    """A seeded sparse subset of the beat grid that carries a mallet.

    Only about ``density`` of the beats strike a mallet, so the bed
    breathes and varies instead of landing a tone on every beat (R053).
    """
    return [rng.random() < density for _ in range(n_beats)]


def synth_bed(
    duration: float,
    seed: int,
    bpm: float,
    events: list[dict],
    sample_rate: int,
    anchors: list[float] | None = None,
) -> list[float]:
    """Synthesize the music bed as a pure function of its arguments.

    A seeded chord pad over a slow breeze wash carries the bed; sparse
    low mallets land on the beat grid, a soft swell rises at each
    narration anchor the caller supplies, and foley marks each event
    time. The mallets are a seeded subset of the beats and sit an octave
    under the voice's range, so the bed breathes as undertones that never
    compete with the spoken word (R053). Same arguments, same samples,
    every time.
    """
    if not isinstance(duration, (int, float)) or isinstance(duration, bool) or duration <= 0:
        raise MixError(f"--duration must be a positive number, got {duration!r}")
    if not BPM_RANGE[0] <= bpm <= BPM_RANGE[1]:
        raise MixError(f"bpm {bpm} is out of range {BPM_RANGE}")
    if not isinstance(sample_rate, int) or isinstance(sample_rate, bool) or not (
        RATE_RANGE[0] <= sample_rate <= RATE_RANGE[1]
    ):
        raise MixError(f"sample rate {sample_rate} is out of range {RATE_RANGE}")
    validate_event(events)
    if anchors is None:
        anchors = []
    if not isinstance(anchors, list):
        raise MixError("anchors must be a list of non-negative numbers")
    for anchor in anchors:
        if not isinstance(anchor, (int, float)) or isinstance(anchor, bool) or anchor < 0:
            raise MixError(f"anchor {anchor!r} must be a non-negative number")
    rng = random.Random(seed)
    count = int(duration * sample_rate)
    samples = [0.0] * count
    beat = 60.0 / bpm
    scale = (0, 3, 5, 7, 10)  # minor pentatonic offsets
    roots = (-21, -16, -14, -19)  # Am - F - G - Em, semitones from A4
    pad_phases = [rng.uniform(0.0, 2.0 * math.pi) for _ in roots]
    n_beats = int(math.ceil(duration / beat))
    # A seeded sparse pattern: only some beats carry a mallet, so the bed
    # breathes instead of striking every beat, and every layer rises from
    # silence so no beat clicks (R047). The mallets sit an octave under
    # the voice's range (R047): undertones, never a lead.
    mallet_pattern = _mallet_pattern(n_beats, rng)
    mallet_semitones = [rng.choice(scale) for _ in range(n_beats)]
    breeze = _breeze(count, sample_rate, rng)
    for i in range(count):
        t = i / sample_rate
        chord_index = int(t / (4 * beat)) % len(roots)
        samples[i] += _chord_pad(t, pad_phases[chord_index], roots[chord_index], beat)
        samples[i] += breeze[i]
    for beat_index in range(n_beats):
        if not mallet_pattern[beat_index]:
            continue
        t0 = beat_index * beat
        freq = _note_freq(-12 + mallet_semitones[beat_index])
        start = int(t0 * sample_rate)
        end = min(count, int((t0 + 2.4) * sample_rate))
        for i in range(start, end):
            samples[i] += _mallet(freq, (i - start) / sample_rate)
    for anchor in anchors:
        freq = _note_freq(roots[0])
        start = int(float(anchor) * sample_rate)
        end = min(count, start + int(3.0 * sample_rate))
        for i in range(max(0, start), end):
            samples[i] += _swell(freq, (i - start) / sample_rate)
    for event in events:
        start = int(event["t"] * sample_rate)
        event_seed = zlib.crc32(f"{event['kind']}:{event['t']}".encode("utf-8"))
        event_rng = random.Random(seed ^ event_seed)
        end = min(count, start + int(2.0 * sample_rate))
        for i in range(max(0, start), end):
            samples[i] += _foley(event["kind"], (i - start) / sample_rate, event_rng)
    fade = min(int(0.8 * sample_rate), count // 2)
    for i in range(fade):
        gain = i / fade
        samples[i] *= gain
        samples[count - 1 - i] *= gain
    return samples


def write_bed_wav(path: Path, samples: list[float], sample_rate: int) -> None:
    """Write mono 16-bit PCM through the stdlib ``wave`` module."""
    if not samples:
        raise MixError("the bed is empty; check --duration")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(
            b"".join(
                int(max(-1.0, min(1.0, s)) * 32767).to_bytes(2, "little", signed=True)
                for s in samples
            )
        )


def load_beats_duration(beats_path: Path) -> float:
    try:
        beats = json.loads(beats_path.read_text(encoding="utf-8"))
        return float(beats["duration"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        raise MixError(f"the beat table is unreadable: {beats_path}: {exc}") from exc


def load_anchors(anchors_path: str | None) -> list[float] | None:
    """Load the narration beat anchors from a JSON file of times.

    The build supplies the sentence and act starts it wants the music to
    breathe on; a bare list or an ``{"anchors": [...]}`` object both load,
    and an unreadable or malformed file refuses by name (R047).
    """
    if not anchors_path:
        return None
    path = Path(anchors_path)
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MixError(f"the anchors file is unreadable: {path}: {exc}") from exc
    if isinstance(raw, dict):
        raw = raw.get("anchors")
    if not isinstance(raw, list):
        raise MixError(f"the anchors file {path} must hold a JSON list of times")
    return [float(anchor) for anchor in raw]


def mix_with_ffmpeg(
    vo: Path, bed: Path, out: Path, filter_chain: str, bed_gain_db: float,
    target_lufs: float = -16.0,
) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg is None:
        raise MixError("ffmpeg is missing; install it and rerun")
    # The master lands at a delivery loudness, not at whatever the sum of the
    # stages measures: a mix at -22 LUFS reads as dead quiet to a viewer, so
    # the chain normalizes to the target with a true-peak bound (R036).
    command = [
        ffmpeg, "-y", "-v", "error",
        "-i", str(vo),
        "-i", str(bed),
        "-filter_complex",
        f"[0:a]{filter_chain}[vo];[1:a]volume={bed_gain_db:.1f}dB[bed];"
        "[vo][bed]amix=inputs=2:duration=first:normalize=0,"
        f"alimiter=limit=0.97:level=false,loudnorm=I={target_lufs:.1f}"
        ":TP=-1.5:LRA=11[out]",
        "-map", "[out]",
        "-ar", "48000", "-ac", "2", "-c:a", "pcm_s16le", str(out),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0:
        raise MixError(f"the mix failed: {result.stderr.strip() or 'unknown error'}")


def run(args: argparse.Namespace) -> int:
    vo = Path(args.vo)
    if not vo.is_file():
        raise MixError(f"the narration file does not exist: {vo}")
    beats_path = Path(args.beats)
    bed_samples_rate = int(args.sample_rate)
    duration = float(args.duration) if args.duration is not None else None
    if duration is None:
        duration = load_beats_duration(beats_path) + 1.0
    events_path = Path(args.events) if args.events else None
    events: object = None
    if events_path is not None:
        try:
            events = json.loads(events_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise MixError(f"the events file is unreadable: {events_path}: {exc}") from exc
    checked_events = validate_event(events)
    anchors = load_anchors(args.anchors)
    bed_gain = float(args.bed_gain)
    if not isinstance(bed_gain, (int, float)) or isinstance(bed_gain, bool) or not -30.0 <= bed_gain <= 0.0:
        raise MixError(f"--bed-gain={bed_gain} is out of range -30..0 dB")
    target_lufs = float(args.target_lufs)
    if not isinstance(target_lufs, (int, float)) or isinstance(target_lufs, bool) or not -32.0 <= target_lufs <= -6.0:
        raise MixError(
            f"--target-lufs={target_lufs} is out of range -32..-6 LUFS"
        )
    samples = synth_bed(
        duration, args.seed, float(args.bpm), checked_events, bed_samples_rate, anchors
    )
    out_dir = Path(args.out)
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    bed_path = out_dir.parent / "bed.wav"
    write_bed_wav(bed_path, samples, bed_samples_rate)
    chain = pace_filter(float(args.vo_gain), float(args.cut), float(args.presence))
    mix_with_ffmpeg(vo, bed_path, out_dir, chain, bed_gain, target_lufs)
    print(f"bed -> {bed_path}", file=sys.stderr)
    print(f"mix -> {out_dir}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--vo", required=True, help="narration WAV from narrate.py")
    parser.add_argument("--beats", required=True, help="beats.json from narrate.py")
    parser.add_argument("--out", required=True, help="mixed WAV output path")
    parser.add_argument("--duration", type=float,
                        help="video duration in seconds (default: beats + 1s tail)")
    parser.add_argument("--events", help="JSON list of {kind, t} foley records")
    parser.add_argument("--anchors",
                        help="JSON list of beat-anchor times the music breathes on")
    parser.add_argument("--seed", type=int, default=7, help="bed seed (default 7)")
    parser.add_argument("--bpm", type=float, default=102.0, help="bed tempo 60-160")
    parser.add_argument("--sample-rate", type=int, default=48000, help="8000-96000")
    parser.add_argument("--vo-gain", type=float, default=0.0, help="-24..24 dB")
    parser.add_argument("--bed-gain", type=float, default=-14.0, help="-30..0 dB")
    parser.add_argument("--target-lufs", type=float, default=-16.0,
                        help="delivery loudness the mix normalizes to, -32..-6 LUFS")
    parser.add_argument("--cut", type=float, default=90.0, help="rumble cut 40-400 Hz")
    parser.add_argument("--presence", type=float, default=3200.0,
                        help="presence lift 500-12000 Hz")
    args = parser.parse_args(argv)
    try:
        return run(args)
    except MixError as exc:
        print(f"mix_audio: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
