"""Catalog content for the arbora harness bundle (US-CONTENT-R007.2 to R007.4)."""

from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "universal_skills" / "skills"
INSTALLER = SKILLS / "universal-installer" / "scripts" / "install.py"
PORTABLE_KEYS = {"name", "description", "license", "metadata", "allowed-tools", "compatibility"}


def _frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    _, head, body = text.split("---", 2)
    return yaml.safe_load(head), body


def _portable(meta: dict, folder: str) -> None:
    assert meta["name"] == folder
    assert re.fullmatch(r"[a-z0-9-]{1,64}", meta["name"])
    assert isinstance(meta["description"], str) and len(meta["description"]) <= 1024
    assert set(meta) <= PORTABLE_KEYS


@pytest.mark.spec("US-CONTENT-R007.2")
def test_catalog_holds_no_door_skill_and_no_copy_of_an_owner_skill() -> None:
    for owned in ("canopy", "arbora-development", "medulla-development"):
        assert not (SKILLS / owned).exists(), owned
    renamed = json.loads((SKILLS / "renamed-skills.json").read_text())["renamed"]
    assert renamed["canopy"] == "using-arbora"


@pytest.mark.spec("US-CONTENT-R007.3")
def test_handoff_skill_states_the_workstream_path_first() -> None:
    meta, body = _frontmatter(SKILLS / "session-handoff" / "SKILL.md")
    _portable(meta, "session-handoff")
    first = body.index("## ")
    assert body[first:].startswith("## The workstream path first")
    section = body[first : body.index("## ", first + 3)]
    assert 'op="workstream.checkpoint"' in section and "2000 characters or fewer" in section
    assert 'op="workstream.get"' in section
    assert "only when the door is unreachable" in section
    assert section.index("workstream.checkpoint") < body.index("create_handoff.py")


def _gate():
    path = ROOT / "scripts" / "check_frontmatter_portability.py"
    spec = importlib.util.spec_from_file_location("us_frontmatter_gate", str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.spec("US-CONTENT-R007.1")
def test_every_skill_frontmatter_is_portable(tmp_path: Path) -> None:
    gate = _gate()
    # Every skill of the catalog passes the strictest contract as written, with no ceiling to hide behind.
    report = gate.scan(str(ROOT / "universal_skills"))
    assert report["frontmatter"] == []
    assert gate.main([str(ROOT / "universal_skills")]) == 0
    with pytest.raises(SystemExit):
        gate.main([str(ROOT / "universal_skills"), "--max-violations", "10"])

    # The untransformed check refuses what the installer transform would have repaired.
    root = tmp_path / "skills"

    def skill(folder: str, front: str) -> list[str]:
        path = root / folder / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"---\n{front}---\n\nbody\n", encoding="utf-8")
        return gate.check_untransformed(path, root)

    good = "name: demo\ndescription: Do the thing. Use when asked.\nmetadata:\n  domain: development\n"
    assert skill("demo", good) == []
    assert any("belong under `metadata`" in v for v in skill("demo", good + "tags: [a]\n"))
    assert any("!= directory" in v for v in skill("other", good))
    assert any("lowercase" in v for v in skill("Demo", good.replace("name: demo", "name: Demo")))
    assert any("> 1024" in v for v in skill("demo", f"name: demo\ndescription: {'x' * 1025}\n"))
    assert any("non-empty string" in v for v in skill("demo", "name: demo\ndescription: [a, b]\n"))


def _installer():
    spec = importlib.util.spec_from_file_location("us_installer", str(INSTALLER))
    module = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(INSTALLER.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path.pop(0)
    return module


@pytest.mark.spec("US-CONTENT-R007.4")
def test_installer_refuses_bundle_profiles_and_writes_nothing(tmp_path: Path) -> None:
    home = tmp_path / "home"
    home.mkdir()
    env = {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(home / ".config")}
    for tool, profile in (
        ("claude", "claude-code"),
        ("opencode", "opencode"),
        ("codex", "codex"),
        ("grok", "grok"),
        ("grok-code", "grok"),
    ):
        done = subprocess.run(
            [sys.executable, str(INSTALLER), "--tool", tool, "--no-xdg"],
            capture_output=True,
            text=True,
            env=env,
            timeout=120,
            stdin=subprocess.DEVNULL,
        )
        assert done.returncode == 2, done.stderr
        assert f"arbora plugin install --harness {profile}" in done.stderr
        assert [p for p in home.rglob("*")] == []
    module = _installer()
    kept = module.drop_bundle_profiles(dict(module.TOOL_PATHS))
    assert not set(kept) & set(module.BUNDLE_PROFILES)
    assert set(module.TOOL_PATHS) - set(module.BUNDLE_PROFILES) == set(kept)
    sys.path.insert(0, str(INSTALLER.parent))
    try:
        import mcp_setup
    finally:
        sys.path.pop(0)
    assert not set(mcp_setup.MCP_CONFIG_PATHS) & set(module.BUNDLE_PROFILES)


@pytest.mark.spec("US-CONTENT-R007.4")
def test_install_removes_renamed_skills(tmp_path: Path) -> None:
    import json

    module = _installer()
    mapping = json.loads((SKILLS / "renamed-skills.json").read_text(encoding="utf-8"))["renamed"]
    assert mapping and all(old != new for old, new in mapping.items())
    # A successor lives here, or in the repository that owns it (R007.2).
    owned_elsewhere = {"using-arbora", "arbora-development", "medulla-development"}
    for successor in filter(None, mapping.values()):
        assert successor in owned_elsewhere or (SKILLS / successor / "SKILL.md").is_file(), successor
    assert not set(mapping) & {p.name for p in SKILLS.iterdir()}
    target = tmp_path / "skills"
    target.mkdir()
    (target / "epistemic-graph-development").mkdir()
    (target / "epistemic-graph-development" / "SKILL.md").write_text("old", encoding="utf-8")
    (target / "using-graph-os").symlink_to(tmp_path)
    (target / "kept-skill").mkdir()
    removed = module.prune_renamed_skills(target, {"medulla-development"})
    assert removed == ["epistemic-graph-development", "using-graph-os"]
    assert sorted(p.name for p in target.iterdir()) == ["kept-skill"]
    (target / "old-a").mkdir()
    assert module.prune_renamed_skills(target, {"old-a"}, {"old-a": "new-a"}) == []
    assert (target / "old-a").is_dir()


@pytest.mark.spec("US-CONTENT-R007.5")
def test_both_installer_commands_import() -> None:
    from universal_skills.core import skill_installer, universal_installer

    assert callable(skill_installer.main)
    assert callable(universal_installer.main)
