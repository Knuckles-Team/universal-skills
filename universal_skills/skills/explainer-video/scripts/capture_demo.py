#!/usr/bin/env python3
"""Capture the one real thing a project video shows: a real run, recorded.

Three modes, each writing `demo.json` that the build reads. The video paints
exactly what was captured, so a claim on screen is a run that happened:

  mcp     start the connector's MCP server over stdio and call real, read-only
          tools (a call whose tool is not marked read-only is refused)
  python  run one Python script in a scratch directory; keep its exact stdout
  shell   run commands in a scratch environment; keep each command and output

Usage:
  capture_demo.py mcp --command <exe> [--arg A ...] --calls calls.json --out demo.json
  capture_demo.py python --python <exe> --script s.py --out demo.json
  capture_demo.py shell --env-json env.json --commands cmds.json --out demo.json
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def numbers_in(obj) -> list[float]:
    out: list[float] = []

    def walk(x):
        if isinstance(x, bool):
            return
        if isinstance(x, (int, float)):
            out.append(float(x))
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(obj)
    return out


async def mcp_mode(command, args, calls, env) -> dict:
    from fastmcp import Client
    from fastmcp.client.transports import StdioTransport
    async with Client(StdioTransport(command=command, args=args, env=env), timeout=180) as c:
        tools = {t.name: t for t in await c.list_tools()}
        done = []
        for call in calls:
            t = tools.get(call["tool"])
            if t is None:
                raise SystemExit(f"UNKNOWN_TOOL: {call['tool']}")
            if not (t.annotations and t.annotations.readOnlyHint):
                raise SystemExit(f"NOT_READ_ONLY: {call['tool']} is not marked read-only; a video never runs it")
            r = await c.call_tool(call["tool"], call["arguments"])
            data = r.data if r.data is not None else json.loads(r.content[0].text)
            done.append({"tool": call["tool"], "arguments": call["arguments"], "result": data, "digest": hashlib.sha256(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()})
    return {"mode": "mcp", "calls": done, "captured_at": datetime.now(timezone.utc).isoformat()}


def python_mode(python, script, work) -> dict:
    src = Path(script).read_text()
    p = subprocess.run([python, "-I", str(Path(script).resolve())], cwd=work, capture_output=True, text=True, timeout=300)
    if p.returncode != 0:
        raise SystemExit(f"RUN_FAILED: exit {p.returncode}: {p.stderr[-400:]}")
    return {"mode": "python", "script": src, "stdout": p.stdout, "captured_at": datetime.now(timezone.utc).isoformat()}


def command_mode(commands: list[list[str]], env: dict, workdir: str) -> dict:
    """Run commands in a scratch home; keep the last command's stdout (JSON when it parses)."""
    last = ""
    for cmd in commands:
        p = subprocess.run(cmd, cwd=workdir, env=env, capture_output=True, text=True, timeout=300)
        if p.returncode != 0:
            raise SystemExit(f"RUN_FAILED: {' '.join(cmd)}: exit {p.returncode}: {p.stderr[-400:]}")
        last = p.stdout
    out = {"mode": "command", "commands": [" ".join(c) for c in commands], "stdout": last, "captured_at": datetime.now(timezone.utc).isoformat()}
    try:
        out["json"] = json.loads(last)
    except ValueError:
        pass
    return out


def install_mode(cmd: str, python: str = "python3") -> dict:
    """Run the install command a viewer is shown, in a fresh environment, and keep what it printed."""
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([python, "-m", "venv", f"{work}/v"], check=True)
        parts = cmd.split()
        if parts[:2] != ["pip", "install"]:
            raise SystemExit("INSTALL_FORM: only `pip install ...` is captured")
        p = subprocess.run([f"{work}/v/bin/pip", "install", "--progress-bar", "off", *parts[2:]], capture_output=True, text=True, timeout=900)
        if p.returncode != 0:
            raise SystemExit(f"INSTALL_FAILED: {p.stderr[-500:]}")
        line = next((ln for ln in p.stdout.splitlines() if ln.startswith("Successfully installed")), "")
        pk = line.replace("Successfully installed", "").split()
        main_pkg = next((x for x in pk if x.lower().startswith(parts[-1].split("/")[-1].split("+")[-1].lower().replace("_", "-")[:6])), pk[0] if pk else "")
        summary = f"Successfully installed {main_pkg}" + (f" and {len(pk) - 1} more" if len(pk) > 1 else "")
        return {"cmd": cmd, "summary": summary, "packages": pk}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="mode", required=True)
    m = sub.add_parser("mcp"); m.add_argument("--command", required=True); m.add_argument("--arg", action="append", default=[]); m.add_argument("--calls", required=True); m.add_argument("--out", required=True)
    p = sub.add_parser("python"); p.add_argument("--python", required=True); p.add_argument("--script", required=True); p.add_argument("--out", required=True)
    k = sub.add_parser("command"); k.add_argument("--cmds", required=True, help="JSON list of argv lists"); k.add_argument("--env", required=True, help="JSON env object"); k.add_argument("--out", required=True)
    i = sub.add_parser("install"); i.add_argument("--cmd", required=True); i.add_argument("--merge", required=True)
    a = ap.parse_args()
    if a.mode == "command":
        with tempfile.TemporaryDirectory() as work:
            demo = command_mode(json.loads(a.cmds), json.loads(a.env), work)
        Path(a.out).write_text(json.dumps(demo, indent=1))
        print(f"captured command: {a.out}")
        return 0
    if a.mode == "install":
        demo = json.loads(Path(a.merge).read_text())
        demo["install"] = install_mode(a.cmd)
        Path(a.merge).write_text(json.dumps(demo, indent=1, default=str))
        print(demo["install"]["summary"])
        return 0
    if a.mode == "mcp":
        calls = json.loads(Path(a.calls).read_text())
        demo = asyncio.run(mcp_mode(a.command, a.arg, calls, {}))
        demo["numbers_float"] = sorted({n for c in demo["calls"] for n in numbers_in(c["arguments"])} | {float(x) for c in demo["calls"] for x in re.findall(r"\d+", json.dumps(c["arguments"]))})
    else:
        with tempfile.TemporaryDirectory() as work:
            demo = python_mode(a.python, a.script, work)
        demo["numbers_float"] = [float(x) for x in re.findall(r"-?\d+\.?\d*", demo["script"] + demo["stdout"])]
    Path(a.out).write_text(json.dumps(demo, indent=1, default=str))
    print(f"captured {a.mode}: {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
