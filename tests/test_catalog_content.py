"""US-CONTENT-R001: the catalog is content found by convention and served natively."""

from __future__ import annotations

import asyncio
import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
PACKAGE = ROOT / "universal_skills"
SKILLS = PACKAGE / "skills"
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def _skill_dirs() -> list[Path]:
    return sorted(p for p in SKILLS.iterdir() if p.is_dir() and not p.name.startswith(("_", ".")))


def _frontmatter_name(skill_md: Path) -> str | None:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None
    head = text[4:].split("\n---", 1)[0]
    for line in head.splitlines():
        if line.startswith("name:"):
            return line.partition(":")[2].strip().strip("'\"")
    return None


@pytest.mark.spec("US-CONTENT-R001.1")
def test_declares_one_content_only_entry_point() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    entry_points = data["project"]["entry-points"]
    assert entry_points["scion_sdk.connector"] == {"universal-skills": "universal_skills"}
    providers = [group for group in entry_points if group.startswith("scion_sdk.") and group != "scion_sdk.connector"]
    assert providers == []
    dependencies = " ".join(data["project"]["dependencies"])
    assert re.search(r"scion-sdk\[[^\]]*\]>=\d+\.\d+\.\d+", dependencies)
    assert not re.search(r"scion-sdk[^\s]*,\s*<", dependencies), "scion-sdk is a floor, never capped"


@pytest.mark.spec("US-CONTENT-R001.2")
def test_every_skill_is_flat_and_named_by_folder() -> None:
    folders = _skill_dirs()
    assert folders, "the catalog holds no skill folder"
    for folder in folders:
        skill_md = folder / "SKILL.md"
        assert skill_md.is_file(), f"{folder.name} has no SKILL.md at its top level"
        assert NAME.fullmatch(folder.name), f"{folder.name} is not a flat lowercase folder name"
        assert _frontmatter_name(skill_md) == folder.name, f"{folder.name}: frontmatter name differs from the folder"
    # A SKILL.md anywhere else must be a bundled asset inside a skill folder, or a vendored upstream snapshot
    # that is rendered into a flat folder; it is never served as a skill of its own.
    names = {folder.name for folder in folders}
    for found in PACKAGE.rglob("SKILL.md"):
        relative = found.relative_to(PACKAGE).parts
        if relative[0] == "upstream" or (relative[0] == "skills" and len(relative) == 3):
            continue
        assert relative[0] == "skills" and relative[1] in names and len(relative) > 3, (
            f"{found.relative_to(ROOT)} is a skill outside skills/<name>/"
        )


@pytest.mark.spec("US-CONTENT-R001.3")
def test_server_lists_every_skill() -> None:
    from fastmcp import Client
    from scion_sdk.connector import build_server

    server = build_server("universal_skills", command_args=["--transport", "stdio"])[1]

    async def listed() -> set[str]:
        async with Client(server) as client:
            return {str(resource.uri) for resource in await client.list_resources()}

    resources = asyncio.run(listed())
    served = {
        uri.removeprefix("skill://").removesuffix("/SKILL.md")
        for uri in resources
        if uri.startswith("skill://") and uri.endswith("/SKILL.md") and uri.count("/") == 3
    }
    assert served == {folder.name for folder in _skill_dirs()}
