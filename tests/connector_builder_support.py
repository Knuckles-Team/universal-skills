"""Shared steps of the scaffold tests that install a generated connector and run the gates on it."""

from __future__ import annotations

import ast
import json
import os
import shutil
import subprocess
import sys
import sysconfig
from pathlib import Path
from typing import Any

import pytest


def manifest_of(init_source: str) -> dict[str, dict[str, Any]]:
    """The declaration manifest of a generated `__init__.py`: method -> entry.

    Each entry's route is resolved through its `endpoint_` constant, so the
    test reads the runtime value the SDK reads, not the source text.
    """
    tree = ast.parse(init_source)
    routes: dict[str, str] = {}
    manifest: list[ast.Dict] = []
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
            continue
        name = node.targets[0].id
        if name.startswith("endpoint_") and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            routes[name] = node.value.value
        elif name == "MANIFEST" and isinstance(node.value, ast.Tuple):
            manifest += [elt for elt in node.value.elts if isinstance(elt, ast.Dict)]
    entries: dict[str, dict[str, Any]] = {}
    for entry in manifest:
        declared = {str(key.value): value for key, value in zip(entry.keys, entry.values, strict=False) if isinstance(key, ast.Constant)}
        method = declared.get("method")
        if not (isinstance(method, ast.Constant) and isinstance(method.value, str)):
            continue
        resolved: dict[str, Any] = {}
        for field, value in declared.items():
            if isinstance(value, ast.Constant):
                resolved[field] = value.value
            elif isinstance(value, ast.Name) and value.id in routes:
                resolved[field] = routes[value.id]
        if isinstance(resolved.get("path"), str):
            entries[str(method.value)] = resolved
    return entries

_PROBE = """
import json
from scion_sdk.connector import build_server
from scion_sdk.mcp.tool_surface import registered_tools
try:
    from scion_sdk.mcp.condensed_surface import condensed_census
except ImportError:
    condensed_census = None
_, mcp = build_server("{package}", command_args=["--transport", "stdio"])
print(json.dumps({{
    "tools": {{name: {{"read": bool(tool.annotations.read_only_hint),
        "destructive": bool(tool.annotations.destructive_hint),
        "args": sorted(tool.parameters.get("properties", {{}})),
        "methods": sorted(tool.parameters.get("properties", {{}}).get("method", {{}}).get("enum", []))}}
        for name, tool in registered_tools(mcp).items()}},
    "census": condensed_census(mcp) if condensed_census else {{}},
}}))
"""


def served_surface(python: Path, package: str, cwd: Path) -> dict:
    """What the installed connector serves: its tools and its served surface census."""
    run = subprocess.run([str(python), "-c", _PROBE.format(package=package)], cwd=cwd, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout.splitlines()[-1])


def sdk_has_condensed(python: Path) -> bool:
    """Whether the SDK of one environment holds the condensed surface (US-CONNECTOR-BUILDER-R015)."""
    return subprocess.run([str(python), "-c", "import scion_sdk.mcp.condensed_surface"], capture_output=True).returncode == 0


def require_condensed_sdk(python: Path) -> None:
    """Skip a check of the served surface when the installed SDK predates it.

    The generated connector targets the lane SDK; a published-only SDK serves
    the layer-1 shape and cannot answer for the condensed surface.
    """
    if not sdk_has_condensed(python):
        pytest.skip("the installed SDK predates the condensed surface; set SCION_SDK_SRC to the SDK checkout")


def install_connector(connector: Path, base: Path) -> Path:
    """The interpreter of a throwaway environment holding the connector with its own dependencies.

    ``SCION_SDK_SRC`` pre-installs a source checkout of the SDK the connector pins:
    its metadata satisfies the pin, so the environment takes it instead of the
    published distribution.
    """
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not installed")
    env = base / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(env)], check=True)
    python = env / "bin" / "python"
    purelib = subprocess.check_output([str(python), "-c", "import sysconfig;print(sysconfig.get_path('purelib'))"], text=True)
    (Path(purelib.strip()) / "shared.pth").write_text(sysconfig.get_path("purelib") + "\n", encoding="utf-8")
    sdk_src = os.environ.get("SCION_SDK_SRC")
    if sdk_src:
        subprocess.run([uv, "pip", "install", "--python", str(python), "-q", "-e", sdk_src], check=True, capture_output=True)
    subprocess.run([uv, "pip", "install", "--python", str(python), "-q", "-e", str(connector)], check=True, capture_output=True)
    return python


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
