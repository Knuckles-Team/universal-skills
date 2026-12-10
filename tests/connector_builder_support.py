"""Shared steps of the scaffold tests that install a generated connector and run the gates on it."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path

import pytest

_PROBE = """
import json
from scion_sdk.connector import build_server
from scion_sdk.mcp.tool_surface import registered_tools
_, mcp = build_server("{package}", command_args=["--transport", "stdio"])
print(json.dumps({{name: {{"read": bool(tool.annotations.read_only_hint),
    "destructive": bool(tool.annotations.destructive_hint),
    "args": sorted(tool.parameters.get("properties", {{}}))}}
    for name, tool in registered_tools(mcp).items()}}))
"""


def install_connector(connector: Path, base: Path) -> Path:
    """The interpreter of a throwaway environment holding the connector with its own dependencies."""
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not installed")
    env = base / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(env)], check=True)
    python = env / "bin" / "python"
    purelib = subprocess.check_output([str(python), "-c", "import sysconfig;print(sysconfig.get_path('purelib'))"], text=True)
    (Path(purelib.strip()) / "shared.pth").write_text(sysconfig.get_path("purelib") + "\n", encoding="utf-8")
    subprocess.run([uv, "pip", "install", "--python", str(python), "-q", "-e", str(connector)], check=True, capture_output=True)
    return python


def served_tools(python: Path, package: str, cwd: Path) -> dict[str, dict]:
    """The tools the installed connector serves: read and destructive hints and argument names."""
    run = subprocess.run([str(python), "-c", _PROBE.format(package=package)], cwd=cwd, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout.splitlines()[-1])


def committed_copy(connector: Path, base: Path, name: str = "repo") -> Path:
    """A committed copy of the generated repository, as the gates read it."""
    repo = base / name
    shutil.copytree(connector, repo)
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@t"}
    for step in (["init", "-q", "-b", "main"], ["add", "--", "."], ["commit", "-q", "-m", "scaffold"]):
        subprocess.run(["git", *step], cwd=repo, check=True, env=env, capture_output=True)
    return repo


def assert_passes_gates(python: Path, connector: Path, base: Path) -> None:
    """The generated repository passes its own tests, the SDK surface check and the shared gates."""
    pytest.importorskip("pipelines_hooks")
    own = subprocess.run(
        [str(python), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rA"],
        cwd=connector, capture_output=True, text=True, timeout=600,
    )
    assert own.returncode == 0, own.stdout[-3000:] + own.stderr[-2000:]
    assert "skipped" not in own.stdout and "connector_conformance::surface_complete" in own.stdout
    repo = committed_copy(connector, base)
    hooks = [sys.executable, "-m", "pipelines_hooks.cli"]
    for gate in (["connector-name", "--root", str(repo), "--strict"], ["connector-surface-audit", "--root", str(repo), "--strict"]):
        done = subprocess.run([*hooks, *gate], cwd=repo, capture_output=True, text=True)
        assert done.returncode == 0, gate[0] + done.stdout + done.stderr
    standard = subprocess.run(
        [sys.executable, "-c", "import sys; from pipelines_hooks.connector import standard; sys.exit(standard.main([]))"],
        cwd=repo, capture_output=True, text=True, env={**os.environ, "PIPELINES_CONNECTOR_PYTHON": str(python)},
    )
    assert standard.returncode == 0, standard.stdout + standard.stderr
