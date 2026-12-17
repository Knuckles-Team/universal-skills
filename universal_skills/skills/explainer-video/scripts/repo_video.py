#!/usr/bin/env python3
"""Render one project video from data: the repository's facts plus one small story.

Nothing here is per repository. The central source reads what the repository
already publishes and renders:

  facts   the connector's own MCP tool list (names, read-only hints), its
          package metadata, its prompts, its README install block and
          credential variables (`derive_facts`)
  demo    the captured run: real tool calls or a real command, with the exact
          output (`capture_demo.py` writes `demo.json`)
  story   at most one small optional file (`docs/video.yml` or a central
          catalogue entry): the problem sentence, the question and the narration

The build refuses before spending any render time when the text fails the text
gates, and after rendering when the frames fail the frame gates
(`video_gates.py`). A passing build writes the MP4, a poster and a review
contact sheet at readable size.

Usage:
  repo_video.py build --story story.json --demo demo.json --facts facts.json \
      --tokens-dir <design token package> --icons-dir <dir> --out-dir out [--jobs 8]
  repo_video.py facts --repo <dir> --mcp <command> [--arg ...] --out facts.json
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import wave
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import video_gates as vg  # noqa: E402

TEMPLATE = HERE.parent / "references" / "templates" / "story_scene.html"
FPS = 30
GAP = 0.35          # silence between sentences, seconds
LEAD = 0.3          # silence before the first sentence
TAIL = 1.0          # held end frame after the last sentence


class BuildError(RuntimeError):
    pass


# ------------------------------------------------------------------- facts

def derive_facts(repo: Path, mcp_command: str | None, mcp_args: list[str], env: dict | None = None) -> dict:
    """What the repository itself supports: the claims every number is checked against."""
    import tomllib
    facts: dict = {"repo": repo.name}
    py = repo / "pyproject.toml"
    if py.is_file():
        meta = tomllib.loads(py.read_text())
        proj = meta.get("project", {})
        facts["package"] = proj.get("name")
        facts["version"] = proj.get("version")
        facts["description"] = proj.get("description")
    readme = (repo / "README.md").read_text() if (repo / "README.md").is_file() else ""
    m = re.search(r"```(?:bash|sh)\n(pip install [^\n]+|uv tool install [^\n]+)\n", readme)
    facts["install"] = m.group(1) if m else None
    facts["credentials"] = sorted(set(re.findall(r"`([A-Z][A-Z0-9_]{3,})`\s*\|?\s*Credential", readme)) | set(re.findall(r"\|\s*`([A-Z][A-Z0-9_]+)`\s*\|\s*Credential", readme)))
    ts = next(iter(repo.rglob("backing/tool_specs.py")), None)
    if ts:
        m2 = re.search(r"INTENT_VERBS[^=]*=\s*\(([^)]*)\)", ts.read_text())
        if m2:
            facts["intent_verbs"] = [x.strip().strip("\"'") for x in m2.group(1).split(",") if x.strip()]
    prompts = []
    for pf in sorted(repo.rglob("prompts/*.json")):
        try:
            prompts.append(json.loads(pf.read_text()).get("identity", {}).get("goal"))
        except Exception:
            pass
    facts["prompt_goals"] = [p for p in prompts if p]
    if mcp_command:
        facts["tools"] = list_tools(mcp_command, mcp_args, env or {})
    return facts


def list_tools(command: str, args: list[str], env: dict) -> list[dict]:
    import asyncio
    from fastmcp import Client
    from fastmcp.client.transports import StdioTransport

    async def run():
        async with Client(StdioTransport(command=command, args=args, env=env), timeout=180) as c:
            return [{"name": t.name, "description": (t.description or "").strip().split("\n")[0],
                     "read_only": bool(t.annotations and t.annotations.readOnlyHint),
                     "params": list((t.inputSchema or {}).get("properties", {})),
                     "required": list((t.inputSchema or {}).get("required", []))} for t in await c.list_tools()]
    return asyncio.run(run())


NUM_WORDS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
             "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty", "twenty-one",
             "twenty-two", "twenty-three", "twenty-four", "twenty-five"]


def fact_values(facts: dict, demo: dict, story: dict | None = None) -> dict:
    """Placeholders a story may use; each is computed from the repository, never typed."""
    v: dict = {}
    tools = facts.get("tools") or []
    v["tool_count"] = str(len(tools))
    v["tool_count_words"] = NUM_WORDS[len(tools)] if len(tools) < len(NUM_WORDS) else str(len(tools))
    ro = [t for t in tools if t["read_only"]]
    v["readonly_count"] = str(len(ro))
    v["readonly_count_words"] = NUM_WORDS[len(ro)] if len(ro) < len(NUM_WORDS) else str(len(ro))
    v["all_read_only"] = "yes" if tools and len(ro) == len(tools) else "no"
    v["intent_verb_count_words"] = NUM_WORDS[len(facts.get("intent_verbs", []))] if facts.get("intent_verbs") else ""
    v["package"] = facts.get("package") or facts.get("repo")
    v["install"] = facts.get("install") or ""
    v["credential"] = (facts.get("credentials") or [""])[0]
    v["repo"] = facts.get("repo")
    if demo.get("calls"):
        args0 = demo["calls"][0]["arguments"]
        v["call_start"] = str(args0.get("start", ""))
        v["call_end"] = str(args0.get("end", ""))
    v["install_source"] = (story or {}).get("install_source") or v["package"]
    res = ((story or {}).get("scenes", {}).get("task", {}) or {}).get("result", {})
    if res.get("kind") == "timeseries_table" and demo.get("calls"):
        na = next_high(demo, res)
        v.update(asked_time=na["asked"], answer_time=na["time"], answer_height=na["height_words"])
    n_checks = len((demo.get("json") or {}).get("checks", []))
    v["check_count"] = str(n_checks)
    v["check_count_words"] = NUM_WORDS[n_checks] if n_checks < len(NUM_WORDS) else str(n_checks)
    return v


def expand(text, values: dict):
    if isinstance(text, str):
        def sub(m):
            k = m.group(1)
            if k not in values:
                raise BuildError(f"UNKNOWN_PLACEHOLDER: {{{k}}} is not a repository fact")
            return str(values[k])
        return re.sub(r"\{([a-z_]+)\}", sub, text)
    if isinstance(text, list):
        return [expand(x, values) for x in text]
    if isinstance(text, dict):
        return {k: expand(x, values) for k, x in text.items()}
    return text


# ---------------------------------------------------------------- narration

def synthesize(sentences: list[dict], out_dir: Path, model_dir: Path, voice: str, speed: float) -> list[dict]:
    """One wav per sentence with a local neural voice; measured, never estimated."""
    import numpy as np
    digest = hashlib.sha256(json.dumps([[x["text"] for x in sentences], voice, speed]).encode()).hexdigest()
    cache = out_dir / "narration.json"
    if cache.is_file() and (out_dir / "narration.wav").is_file():
        c = json.loads(cache.read_text())
        if c["digest"] == digest:
            for s, t in zip(sentences, c["times"]):
                s["start"], s["end"] = t
            return sentences
    from kokoro_onnx import Kokoro
    k = Kokoro(str(model_dir / "kokoro-v1.0.onnx"), str(model_dir / "voices-v1.0.bin"))
    sr = 24000
    cursor = LEAD
    chunks = [np.zeros(int(LEAD * sr), dtype="float32")]
    for s in sentences:
        samples, rate = k.create(s["text"], voice=voice, speed=speed, lang="en-us")
        assert rate == sr
        dur = len(samples) / sr
        s["start"], s["end"] = round(cursor, 3), round(cursor + dur, 3)
        chunks.append(samples.astype("float32"))
        chunks.append(np.zeros(int(GAP * sr), dtype="float32"))
        cursor += dur + GAP
    chunks.append(np.zeros(int(TAIL * sr), dtype="float32"))
    audio = np.concatenate(chunks)
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2")
    wav = out_dir / "narration.wav"
    with wave.open(str(wav), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())
    cache.write_text(json.dumps({"digest": digest, "times": [[x["start"], x["end"]] for x in sentences]}))
    return sentences


# -------------------------------------------------------------- storyboard

def next_high(demo: dict, r: dict) -> dict:
    """The answer to 'when is the next high tide', relative to the time the question is asked (the call's start)."""
    call = next(c for c in demo["calls"] if c["tool"] == r["rows_tool"])
    data = call["result"]; tz = jpath(data, r["tz"])
    t0 = datetime.fromisoformat(call["arguments"]["start"].replace("Z", "+00:00"))
    for e in jpath(data, r["rows_from"]):
        if e[r["high_key"]] and datetime.fromisoformat(e["time"].replace("Z", "+00:00")) >= t0:
            lvl = e[r["value_key"]]
            return {"asked": tz_fmt(call["arguments"]["start"], tz).split(", ")[1], "time": tz_fmt(e["time"], tz).split(", ")[1],
                    "height_words": f"{lvl:.1f} metres", "height_short": f"{lvl:.1f} m"}
    raise BuildError("NO_ANSWER: the captured run holds no high tide after the time of asking")


def tz_fmt(iso: str, tz: str) -> str:
    d = datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(ZoneInfo(tz))
    return d.strftime("%a %-d %b, %-I:%M %p")


def jpath(obj, path: str):
    for part in path.split("."):
        obj = obj[int(part)] if isinstance(obj, list) else obj[part]
    return obj


def at(sent: dict, ref: str, off: float = 0.0) -> float:
    s = sent[ref]
    return round(s["start"] + off, 3)


def resolve(story: dict, demo: dict, facts: dict, tokens: dict, icons: dict, sent_by_id: dict) -> dict:
    """Turn the story and the captured run into the storyboard the page paints."""
    sb: dict = {"tokens": tokens, "meta": {}, "scenes": [], "captions": []}
    sb["meta"] = {"name": story["name"], "label": story["label"], "icon": icons[story["icon"]]}
    for i, s in enumerate(story["sentences"]):
        sb["captions"].append({"i": i, "start": s["start"], "end": s["end"], "text": s["text"]})
    sb["duration"] = round(story["sentences"][-1]["end"] + TAIL, 3)
    scn = story["scenes"]
    spans: dict[str, list[dict]] = {}
    for s in story["sentences"]:
        spans.setdefault(s["scene"], []).append(s)
    order = [k for k in ["problem", "task", "connect", "start"] if k in spans]
    for n, key in enumerate(order):
        ss = spans[key]
        start = 0.0 if n == 0 else round(ss[0]["start"] - 0.4, 3)
        end = sb["duration"] if n == len(order) - 1 else round(spans[order[n + 1]][0]["start"] - 0.15, 3)
        d = scn[key]
        sc: dict = {"kind": key, "start": start, "end": end, "step": ["problem", "task", "connect", "start"].index(key)}
        A = lambda ref, off=0.0: at(sent_by_id, ref, off)  # noqa: E731
        if key == "problem":
            sc.update(headline=d["headline"], sub=d["sub"], cards=[{**c, "t": A(c["at"], c.get("off", 0.2))} for c in d["cards"]])
            sc["start"] = 0.0
        elif key == "task":
            sc.update(question_label=d["question_label"], question=d["question"], code_title=d["code_title"], result_title=d["result_title"])
            code = d["code"]
            sc["code"] = [{"text": ln["text"], "page": ln.get("page", 0), "t0": A(ln["at"], ln.get("off", 0.0)), "t1": A(ln["at"], ln.get("off", 0.0) + ln.get("dur", 2.2))} for ln in code]
            for ln in sc["code"]:  # a later page replaces the earlier ones when its first line starts
                later = [x["t0"] for x in sc["code"] if x["page"] > ln["page"]]
                ln["hide_at"] = min(later) - 0.05 if later else None
            sc["code_t"] = sc["code"][0]["t0"]
            sc["code_size"] = d.get("code_size", 31)
            note = d.get("code_note")
            if note:
                tool = next((t for t in facts.get("tools", []) if t["name"] == d.get("code_note_tool")), None)
                if tool is None or not tool["read_only"]:
                    raise BuildError("UNGROUNDED_NOTE: the code note claims a read-only call the connector does not mark read-only")
                sc["code_note"] = note
            sc["code_pre"] = {"lines": pre_lines(d["code_pre"], facts)}
            rp = d["result_pre"]
            sc["result_pre"] = {"text": desc_of(rp["text"], facts), "badge": rp["badge"], "needs": needs_of(rp.get("tool"), facts), "list": pre_list(rp.get("list_from"), demo, facts)}
            sc["result_t"] = A(d["result"]["at"], d["result"].get("off", 0.0))
            sc["result"] = build_result(d["result"], demo, A)
        elif key == "connect":
            sc.update(nodes=[{**nd, "t": A(nd["at"], nd.get("off", 0.0))} for nd in d["nodes"]],
                      facts=[{**f, "t": A(f["at"], f.get("off", 0.0))} for f in d["facts"]])
        elif key == "start":
            sc.update(term_title=d["term_title"], then_title=d["then_title"], then=d["then"], then_t=A(d["then_at"], d.get("then_off", 0.0)), links_title=d["links_title"])
            sc["commands"] = [{"text": c["text"], "t0": A(c["at"], c.get("off", 0.0)), "t1": A(c["at"], c.get("off", 0.0) + c.get("dur", 2.0))} for c in d["commands"]]
            sc["links"] = [{**k, "t": A(k["at"], k.get("off", 0.0))} for k in d["links"]]
            sc["install_output"] = (demo.get("install") or {}).get("summary", "")
        sb["scenes"].append(sc)
    return sb


def pre_lines(lines: list[str], facts: dict) -> list[str]:
    out: list[str] = []
    names = [t["name"] for t in facts.get("tools", [])]
    for ln in lines:
        m = re.fullmatch(r"@tools:(\d+)", ln)
        if m:
            n = int(m.group(1))
            out += names[:n] + [f"... and {len(names) - n} more"]
        else:
            out.append(ln)
    return out


def pre_list(spec: str | None, demo: dict, facts: dict | None = None) -> list[str]:
    """Names the real run will show, read from the run itself: a JSON path or the keys of the last printed dict."""
    if not spec:
        return []
    if spec.startswith("params:"):
        tool = next(t for t in (facts or {}).get("tools", []) if t["name"] == spec[7:])
        return [p + ("  (needed)" if p in tool["required"] else "") for p in tool["params"]]
    if spec == "keys:last_stdout_dict":
        import ast
        last = [ln for ln in demo["stdout"].strip().split("\n") if ln.strip()][-1]
        return [str(k) for k in ast.literal_eval(last)]
    path, key = spec.split("|")
    return [str(i[key]).replace("_", " ") for i in jpath(demo["json"], path)]


def needs_of(tool: str | None, facts: dict) -> str:
    for t in facts.get("tools", []):
        if t["name"] == tool:
            req = t.get("required", [])
            opt = [x for x in t.get("params", []) if x not in req]
            return ("Needs: " + ", ".join(req) + ". " if req else "") + ("Optional: " + ", ".join(opt) + "." if opt else "")
    return ""


def desc_of(text: str, facts: dict) -> str:
    m = re.fullmatch(r"@desc:([a-z0-9_]+)", text)
    if not m:
        return text
    for t in facts.get("tools", []):
        if t["name"] == m.group(1):
            return t["description"]
    raise BuildError(f"UNKNOWN_TOOL: {m.group(1)} is not served by the connector")


def build_result(r: dict, demo: dict, A) -> dict:
    kind = r["kind"]
    if kind == "timeseries_table":
        call = next(c for c in demo["calls"] if c["tool"] == r["rows_tool"])
        data = call["result"]
        tz = jpath(data, r["tz"])
        rows = []
        for i, e in enumerate(jpath(data, r["rows_from"])[: r.get("max_rows", 4)]):
            rows.append({"label": e[r["label_key"]], "high": bool(e[r["high_key"]]), "when": tz_fmt(e["time"], tz), "level": f"{e[r['value_key']]:.1f} m", "t": A(r["at"], r.get("off", 0.0) + 1.6 + 0.25 * i)})
        series = next(c for c in demo["calls"] if c["tool"] == r["series_tool"])["result"]
        pts = jpath(series, r["series_from"])
        times = [datetime.fromisoformat(p["time"].replace("Z", "+00:00")).timestamp() for p in pts]
        vals = [p[r["value_key"]] for p in pts]
        lo_t, hi_t = min(times), max(times)
        curve = [((tt - lo_t) / (hi_t - lo_t), vv) for tt, vv in zip(times, vals)]
        marks = []
        for e in jpath(data, r["rows_from"])[: r.get("max_rows", 4)]:
            et = datetime.fromisoformat(e["time"].replace("Z", "+00:00")).timestamp()
            if lo_t <= et <= hi_t:
                marks.append({"at": (et - lo_t) / (hi_t - lo_t), "v": e[r["value_key"]], "high": bool(e[r["high_key"]]), "text": ("High " if e[r["high_key"]] else "Low ") + tz_fmt(e["time"], tz).split(", ")[1]})
        station = jpath(data, r["station"])
        meta = f"{station} - metres above chart datum"
        ax0 = tz_fmt(datetime.fromtimestamp(lo_t, ZoneInfo("UTC")).isoformat(), tz).split(", ")[0]
        ax1 = tz_fmt(datetime.fromtimestamp(hi_t, ZoneInfo("UTC")).isoformat(), tz).split(", ")[0]
        na = next_high(demo, r)
        answer = {"text": f"Next high tide: {na['time']}, {na['height_short']}", "t": A(r["at"], r.get("off", 0.0))}
        return {"kind": "tide", "answer": answer, "rows": rows, "curve": {"pts": curve, "axis0": ax0, "axis1": ax1}, "marks": marks, "chart_t": A(r["chart_at"], r.get("chart_off", 0.0)), "meta": meta, "meta_t": A(r["meta_at"], r.get("meta_off", 0.0))}
    if kind == "terminal":
        out = demo["stdout"].rstrip("\n").split("\n")
        lines = [{"text": ln, "t0": A(r["at"], r.get("off", 0.0) + 0.45 * i), "t1": A(r["at"], r.get("off", 0.0) + 0.45 * i + 0.4)} for i, ln in enumerate(out)]
        return {"kind": "terminal", "lines": lines, "t": lines[0]["t0"]}
    if kind == "record":
        import ast
        out = [ln for ln in demo["stdout"].strip().split("\n") if ln.strip()]
        rec = ast.literal_eval(out[-1])
        rows = []
        for i, (key, label) in enumerate(r["fields"]):
            val = rec[key]
            rows.append({"label": label, "value": str(val), "bar": float(val) if key == r.get("bar_key") else None, "t": A(r["at"], r.get("off", 0.0) + r.get("step", 0.7) * i)})
        return {"kind": "record", "rows": rows, "meta": " / ".join(ln for ln in out[:-1]), "meta_t": A(r["meta_at"], r.get("meta_off", 0.0))}
    if kind == "lines":
        data = demo["json"]
        items = [{"label": str(i[r["label_key"]]).replace("_", " "), "ok": bool(i[r["ok_key"]])} for i in jpath(data, r["items_from"])]
        step = r.get("step", 0.5)
        lines = []
        for i, it in enumerate(items):
            mark = "&#10003;" if it["ok"] else "&#10007;"
            color = "var(--status-success)" if it["ok"] else "var(--destructive)"
            lines.append({"html": f'<span style="color:{color};font-weight:800">{mark}</span>&nbsp; {it["label"]}', "t": A(r["at"], r.get("off", 0.0) + step * i)})
        lines.append({"html": f'<span style="font-weight:800">Summary: {jpath(data, r["summary_from"])}</span>', "t": A(r["summary_at"], r.get("summary_off", 0.0))})
        return {"kind": "lines", "lines": lines}
    raise BuildError(f"UNKNOWN_RESULT_KIND: {kind}")


# ------------------------------------------------------------------ render

def render(out_dir: Path, sb: dict, jobs: int) -> dict:
    """Paint each distinct screen once; every frame that shows it reuses the image."""
    from multiprocessing import Pool
    html = TEMPLATE.read_text()
    sbj = json.dumps(sb).replace("</", "<\\/")
    # the page expects curve as an array with axis fields
    sbj = sbj
    page = out_dir / "scene.html"
    page.write_text(html.replace("<script>\n\"use strict\";", "<script>window.__SB = " + sbj + ";</script>\n<script>\n\"use strict\";", 1))
    n = int(sb["duration"] * FPS)
    times = [i / FPS for i in range(n)]
    shots = out_dir / "shots"; shots.mkdir(exist_ok=True)
    keys = _keys(page, times)
    uniq: dict[str, int] = {}
    for i, k in enumerate(keys):
        uniq.setdefault(k, i)
    todo = list(uniq.values())
    chunks = [todo[i::jobs] for i in range(jobs)]
    with Pool(jobs) as pool:
        results = pool.starmap(_shoot, [(str(page), c, times, str(shots)) for c in chunks if c])
    probes = {}
    for r in results:
        probes.update(r)
    frames = out_dir / "frames"; frames.mkdir(exist_ok=True)
    for f in frames.glob("*.png"):
        f.unlink()
    for i, k in enumerate(keys):
        src = shots / f"{uniq[k]:05d}.png"
        os.link(src, frames / f"{i:05d}.png")
    return {"keys": keys, "first": uniq, "probes": probes, "times": times, "page": str(page)}


def _keys(page: Path, times: list[float]) -> list[str]:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-device-scale-factor=1"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto(page.resolve().as_uri())
        pg.evaluate("window.__ASSETS_READY")
        keys = pg.evaluate("ts => ts.map(t => window.renderAtTime(t))", times)
        b.close()
    return keys


def _shoot(page: str, idxs: list[int], times: list[float], shots: str) -> dict:
    from playwright.sync_api import sync_playwright
    probes = {}
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--force-device-scale-factor=1"])
        pg = b.new_page(viewport={"width": 1920, "height": 1080})
        pg.goto(Path(page).resolve().as_uri())
        pg.evaluate("window.__ASSETS_READY")
        for i in idxs:
            pg.evaluate("t => window.renderAtTime(t)", times[i])
            pg.screenshot(path=f"{shots}/{i:05d}.png")
            probes[i] = pg.evaluate("window.__probe()")
        b.close()
    return probes


def encode(out_dir: Path, audio: Path, final: Path, threads: int) -> None:
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(out_dir / "frames" / "%05d.png"), "-i", str(audio),
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-threads", str(threads),
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", str(final)]
    subprocess.run(cmd, check=True)


# ------------------------------------------------------------- frame gates

def frame_gates(out_dir: Path, rr: dict, sb: dict) -> tuple[list[dict], dict]:
    from PIL import Image
    import numpy as np
    findings: list[dict] = []
    keys, first, probes, times = rr["keys"], rr["first"], rr["probes"], rr["times"]
    # run lengths per distinct screen
    runs: dict[str, int] = {}
    for k in keys:
        runs[k] = runs.get(k, 0) + 1
    bg = None
    stats = {"unique_screens": len(first), "frames": len(keys), "ink_min": 1.0, "hole_max": 0.0}
    content_box = (64, 128, 64 + 1792, 128 + 740)
    seen_scene_hash: dict[int, int] = {}
    longest_still = 0.0
    run = 0
    for i, k in enumerate(keys):
        run = run + 1 if i and keys[i - 1] == k else 1
        longest_still = max(longest_still, run / FPS)
    if longest_still > vg.MAX_STILL_SECONDS:
        findings.append({"check": "STALE_FRAME", "t": 0, "evidence": f"the screen does not change for {longest_still:.1f}s (limit {vg.MAX_STILL_SECONDS}s)"})
    for k, i in sorted(first.items(), key=lambda kv: kv[1]):
        t = times[i]
        settled = runs[k] >= 5
        pr = probes[i]
        findings += vg.probe_gates(t, pr, settled=settled)
        if runs[k] >= 8:  # a screen a viewer actually reads
            img = Image.open(out_dir / "shots" / f"{i:05d}.png").convert("RGB")
            arr = np.asarray(img)
            bgc = tuple(int(x) for x in arr[130, 30])
            ink, hole = vg.occupancy(arr, bgc, content_box)
            stats["ink_min"] = min(stats["ink_min"], ink); stats["hole_max"] = max(stats["hole_max"], hole)
            if ink < vg.MIN_INK_SHARE:
                findings.append({"check": "EMPTY_FRAME", "t": t, "evidence": f"only {ink:.0%} of the content area carries ink (min {vg.MIN_INK_SHARE:.0%})"})
            if hole > vg.MAX_HOLE_SHARE:
                findings.append({"check": "EMPTY_FRAME", "t": t, "evidence": f"an empty hole covers {hole:.0%} of the content area (max {vg.MAX_HOLE_SHARE:.0%})"})
    # scene stills must differ: sample the middle of each scene
    hashes = []
    for sc in sb["scenes"]:
        tm = (sc["start"] + sc["end"]) / 2
        idx = min(int(tm * FPS), len(keys) - 1)
        img = Image.open(out_dir / "frames" / f"{idx:05d}.png")
        hashes.append((sc["kind"], vg.phash(img)))
    for a in range(len(hashes)):
        for b in range(a + 1, len(hashes)):
            d = vg.hamming(hashes[a][1], hashes[b][1])
            if d < vg.MIN_SCENE_HASH_DISTANCE:
                findings.append({"check": "REPEATED_VIEW", "t": 0, "evidence": f"scenes {hashes[a][0]} and {hashes[b][0]} look alike (distance {d})"})
    # dedupe
    seen = set(); uniq = []
    for f in findings:
        key = (f["check"], f["evidence"])
        if key not in seen:
            seen.add(key); uniq.append(f)
    return uniq, stats


def contact_sheet(out_dir: Path, sb: dict, rr: dict) -> Path:
    """Review sheet at readable size: two frames per row, 960 px each; one tile per sentence middle."""
    from PIL import Image, ImageDraw
    caps = sb["captions"]
    tiles = []
    for c in caps:
        tm = (c["start"] + c["end"]) / 2
        idx = min(int(tm * FPS), len(rr["keys"]) - 1)
        tiles.append((tm, Image.open(out_dir / "frames" / f"{idx:05d}.png").convert("RGB").resize((960, 540), Image.LANCZOS)))
    cols = 2
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 960 + (cols + 1) * 8, rows * 566 + (rows + 1) * 8), (30, 30, 30))
    d = ImageDraw.Draw(sheet)
    for n, (tm, im) in enumerate(tiles):
        x = 8 + (n % cols) * (960 + 8); y = 8 + (n // cols) * (566 + 8)
        sheet.paste(im, (x, y))
        d.text((x + 8, y + 544), f"{tm:5.1f}s  sentence {n}", fill=(255, 255, 255))
    p = out_dir / "contact.jpg"
    sheet.save(p, quality=88)
    return p


# -------------------------------------------------------------------- main

def load_story(path: Path) -> dict:
    """The story file: JSON, or the one optional `docs/video.yml` of a repository."""
    text = path.read_text(encoding="utf-8")
    if path.suffix in (".yml", ".yaml"):
        try:
            import yaml
        except ImportError as exc:  # pragma: no cover - environment
            raise BuildError("MISSING_YAML: reading docs/video.yml needs PyYAML") from exc
        data = yaml.safe_load(text)
    else:
        data = json.loads(text)
    if not isinstance(data, dict) or "sentences" not in data or "scenes" not in data:
        raise BuildError(f"BAD_STORY: {path} must hold `sentences` and `scenes`")
    return data


def readme_install(repo: Path) -> str | None:
    """The install line the README documents (first pip or uv tool install in a shell block)."""
    readme = repo / "README.md"
    if not readme.is_file():
        return None
    m = re.search(r"```(?:bash|sh)\n(pip install [^\n]+|uv tool install [^\n]+)\n", readme.read_text())
    return m.group(1).strip() if m else None


def install_findings(displayed: str, readme_line: str | None, shown_tools: set[str], installed_tools: set[str] | None) -> list[str]:
    """INSTALL_PATH: the install shown must be the documented one and must give the tools shown."""
    out = []
    if readme_line and " ".join(readme_line.split()) != " ".join(displayed.split()):
        out.append(f"the video installs with `{displayed}` but the README documents `{readme_line}`")
    if installed_tools is not None and shown_tools - installed_tools:
        missing = ", ".join(sorted(shown_tools - installed_tools)[:4])
        out.append(f"the displayed install does not provide tools the video relies on ({missing})")
    return out


def installed_tool_set(displayed: str, serve: list[str], work: Path, runner=subprocess.run) -> set[str]:
    """Run the displayed install in a fresh environment, start the server it installs and list its tools."""
    venv = work / "venv"
    runner([sys.executable, "-m", "venv", str(venv)], check=True)
    bindir = venv / "bin"
    runner([str(bindir / "pip"), "install", "-q", *displayed.split()[2:]], check=True)
    tools = list_tools(str(bindir / serve[0]), serve[1:], {})
    return {t["name"] for t in tools}


def tokens_from(pkg: Path) -> dict:
    tokens = {}
    in_root = False
    for line in (pkg / "tokens.css").read_text().splitlines():
        s = line.strip()
        if not in_root:
            if s.startswith(":root"):
                in_root = True
            continue
        if s == "}":
            break
        m = re.match(r"\s*(--[a-z0-9-]+)\s*:\s*(.+?);\s*$", line)
        if m:
            tokens[m.group(1)] = m.group(2)
    if not tokens:
        raise BuildError("MISSING_TOKENS: tokens.css holds no :root variables")
    return tokens


def icon_uri(path: Path) -> str:
    mime = "image/svg+xml" if path.suffix == ".svg" else "image/png"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("facts"); f.add_argument("--repo", required=True); f.add_argument("--mcp"); f.add_argument("--arg", action="append", default=[]); f.add_argument("--out", required=True)
    b = sub.add_parser("build")
    for a in ("--demo", "--facts", "--tokens-dir", "--icons-dir", "--out-dir", "--model-dir"):
        b.add_argument(a, required=True)
    b.add_argument("--story", help="story file (.json or .yml); default is <repo>/docs/video.yml")
    b.add_argument("--repo", help="the repository: its README install line is compared with the one shown")
    b.add_argument("--check-install", action="store_true", help="run the displayed install in a fresh environment and compare its tools")
    b.add_argument("--voice", default="af_heart"); b.add_argument("--speed", type=float, default=1.05); b.add_argument("--jobs", type=int, default=8)
    b.add_argument("--text-only", action="store_true", help="run the text gates and stop")
    args = ap.parse_args(argv)
    if args.cmd == "facts":
        facts = derive_facts(Path(args.repo), args.mcp, args.arg)
        Path(args.out).write_text(json.dumps(facts, indent=1))
        print(f"facts: {len(facts.get('tools', []))} tools, install {facts.get('install')!r}")
        return 0
    out = Path(args.out_dir); out.mkdir(parents=True, exist_ok=True)
    story_path = Path(args.story) if args.story else (Path(args.repo) / "docs" / "video.yml" if args.repo else None)
    if story_path is None or not story_path.is_file():
        print("error: NO_STORY: give --story or a repository with docs/video.yml", file=sys.stderr)
        return 2
    story = load_story(story_path)
    demo = json.loads(Path(args.demo).read_text())
    facts = json.loads(Path(args.facts).read_text())
    values = fact_values(facts, demo, story)
    story = expand(story, values)
    sent_by_id = {s["id"]: s for s in story["sentences"]}
    # text gates first: refuse before any synthesis or render time is spent
    allowed_numbers = {int(x) for x in [values["tool_count"], values["readonly_count"]] if str(x).isdigit()}
    allowed_numbers |= {int(x) for x in demo.get("numbers", [])}
    allowed_numbers |= {len(facts.get("intent_verbs", []))} - {0}
    allowed_numbers |= {len((demo.get("json") or {}).get("checks", []))} - {0}
    allowed_numbers |= {int(x) for x in demo_numbers(demo) if x == int(x)}
    allowed_numbers |= {int(x) for x in story.get("numbers", [])}
    allowed_numbers |= {int(x) for k in ("asked_time", "answer_time", "answer_height") for x in re.findall(r"\d+", str(values.get(k, "")))}
    demo.setdefault("numbers_float", [])
    demo["numbers_float"] += [float(x) for k in ("answer_height",) for x in re.findall(r"\d+\.?\d*", str(values.get(k, "")))]
    facts_for_gate = {"numbers": allowed_numbers, "tools": {t["name"] for t in facts.get("tools", [])},
                      "urls": story.get("urls", []), "numbers_float": demo_numbers(demo)}
    run_src = " ".join((demo.get("script", "") + " " + " ".join(demo.get("commands", []))).split())
    for ln in story["scenes"].get("task", {}).get("code", []):
        txt = " ".join(ln["text"].split())
        if demo.get("script") is not None or demo.get("commands"):
            if txt not in run_src:
                print(f"REFUSED CODE_NOT_RUN: shown but not in the captured run: {txt}", file=sys.stderr)
                return 2
    pre = {"sentences": story["sentences"], "screen": story.get("screen", []), "glossed": story.get("glossed", [])}
    screen_strings = collect_story_screen(story)
    pre["screen"] = screen_strings
    findings = vg.text_gates(pre, facts_for_gate)
    (out / "text-gates.json").write_text(json.dumps(findings, indent=1))
    if findings:
        for x in findings:
            print(f"REFUSED {x['check']}: {x['evidence']} :: {x['text'][:90]}", file=sys.stderr)
        return 2
    dead = check_links(story)
    if dead:
        for d in dead:
            print(f"REFUSED DEAD_LINK: {d}", file=sys.stderr)
        return 2
    start_cmds = [c["text"] for c in story["scenes"].get("start", {}).get("commands", [])]
    displayed = next((c for c in start_cmds if c.startswith(("pip install", "uv tool install"))), None)
    if displayed and args.repo:
        problems = install_findings(displayed, readme_install(Path(args.repo)), set(), None)
        if args.check_install and displayed.startswith("pip install") and len(start_cmds) > 1:
            import tempfile
            with tempfile.TemporaryDirectory() as td:
                got = installed_tool_set(displayed, start_cmds[-1].split(), Path(td))
            problems = install_findings(displayed, readme_install(Path(args.repo)), {t["name"] for t in facts.get("tools", [])}, got)
        for pr in problems:
            print(f"REFUSED INSTALL_PATH: {pr}", file=sys.stderr)
        if problems:
            return 2
    if args.text_only:
        print("text gates passed")
        return 0
    t0 = time.time()
    synthesize(story["sentences"], out, Path(args.model_dir), args.voice, args.speed)
    t_nar = time.time() - t0
    icons = {k: icon_uri(Path(args.icons_dir) / v) for k, v in story["icons"].items()}
    sb = resolve(story, demo, facts, tokens_from(Path(args.tokens_dir)), icons, sent_by_id)
    # icons in connect nodes
    for sc in sb["scenes"]:
        for nd in sc.get("nodes", []):
            if nd.get("icon_key"):
                nd["icon"] = icons[nd["icon_key"]]
    (out / "storyboard.json").write_text(json.dumps({k: v for k, v in sb.items() if k != "tokens"}, indent=1))
    t1 = time.time()
    rr = render(out, sb, args.jobs)
    t_ren = time.time() - t1
    gate, stats = frame_gates(out, rr, sb)
    (out / "frame-gates.json").write_text(json.dumps({"findings": gate, "stats": stats}, indent=1))
    contact_sheet(out, sb, rr)
    if gate:
        for x in gate[:40]:
            print(f"REFUSED {x['check']} t={x.get('t', 0):.1f}: {x['evidence']}", file=sys.stderr)
        print(f"{len(gate)} frame findings; contact sheet at {out / 'contact.jpg'}", file=sys.stderr)
        return 3
    t2 = time.time()
    final = out / "final.mp4"
    encode(out, out / "narration.wav", final, args.jobs)
    from PIL import Image
    Image.open(out / "frames" / f"{int(sb['scenes'][1]['start'] * FPS + 45):05d}.png").save(out / "poster.png")
    t_enc = time.time() - t2
    m = {"duration": sb["duration"], "frames": len(rr["keys"]), "unique_screens": stats["unique_screens"], "narration_s": round(t_nar, 1), "render_s": round(t_ren, 1), "encode_s": round(t_enc, 1), "bytes": final.stat().st_size, "stats": stats}
    (out / "measurements.json").write_text(json.dumps(m, indent=1))
    print(json.dumps(m))
    return 0


SKIP_KEYS = {"at", "off", "dur", "icon", "icon_key", "kind", "rows_tool", "series_tool", "rows_from", "series_from", "label_key",
             "high_key", "value_key", "tz", "station", "scene", "id", "glyph", "then_at", "then_off", "chart_at", "meta_at", "summary_at"}


def demo_numbers(demo: dict) -> list[float]:
    """Every number the captured run itself contains: arguments, script, command lines."""
    blob = json.dumps([c["arguments"] for c in demo.get("calls", [])]) + demo.get("script", "") + demo.get("stdout", "")
    nums = {float(x) for x in re.findall(r"\d+\.?\d*", blob)}
    return sorted(nums | {float(x) for x in demo.get("numbers_float", [])})


def check_links(story: dict) -> list[str]:
    """Every link painted on screen must answer; a link that does not is refused."""
    import urllib.request
    bad = []
    for k in story["scenes"].get("start", {}).get("links", []):
        url = k["url"] if k["url"].startswith("http") else "https://" + k["url"]
        try:
            req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "video-gate"})
            with urllib.request.urlopen(req, timeout=20) as r:
                if r.status >= 400:
                    bad.append(f"{url} answered {r.status}")
        except Exception as exc:  # noqa: BLE001 - a dead link is the finding
            bad.append(f"{url}: {exc}")
    return bad


def collect_story_screen(story: dict) -> list[str]:
    """Every string a viewer can read in the scenes, for the text gates."""
    out: list[str] = []

    def walk(x, k=""):
        if isinstance(x, str):
            if k not in SKIP_KEYS:
                out.append(x)
        elif isinstance(x, list):
            for y in x:
                walk(y, k)
        elif isinstance(x, dict):
            for kk, y in x.items():
                walk(y, kk)
    walk(story["scenes"])
    return [s for s in out if len(s) > 1 and not s.startswith("@")]


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BuildError as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(2)
