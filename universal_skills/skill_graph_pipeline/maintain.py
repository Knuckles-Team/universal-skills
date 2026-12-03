"""Maintenance of a built graph: verify, restyle, distill and read back its sources."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .manifest import digest, write_sources_manifest
from .models import SourceSpec
from .render import render_skill_md, write_index


def read_json(path: Path) -> dict[str, Any]:
    return dict(json.loads(path.read_text(encoding="utf-8")))


def specs_from_manifest(skill_dir: Path) -> list[SourceSpec]:
    """The sources a graph was built from, as recorded in ``sources.json``."""
    sources = read_json(skill_dir / "sources.json")["sources"]
    return [
        SourceSpec(s["kind"], s["uri"], dict(s.get("options", {}))) for s in sources
    ]


def verify(skill_dir: Path) -> list[str]:
    """Problems found by comparing the record with the files on disk."""
    problems: list[str] = []
    manifest = read_json(skill_dir / "sources.json")
    for entry in manifest["files"]:
        target = skill_dir / entry["path"]
        if not target.is_file():
            problems.append(f"missing: {entry['path']}")
        elif digest(target.read_bytes()) != entry["sha256"]:
            problems.append(f"changed: {entry['path']}")
    for section in read_json(skill_dir / "index.json")["sections"]:
        if not (skill_dir / section["path"]).is_file():
            problems.append(f"index path missing: {section['path']}")
    return problems


def _meta_from_disk(skill_dir: Path) -> dict[str, Any]:
    manifest = read_json(skill_dir / "sources.json")
    index = read_json(skill_dir / "index.json")
    front = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    description = next(
        (
            line.split(":", 1)[1].strip()
            for line in front.splitlines()
            if line.startswith("description:")
        ),
        manifest["name"],
    )
    return {
        "name": manifest["name"],
        "version": manifest["skill_graph_version"],
        "description": description,
        "kinds": sorted({s["kind"] for s in manifest["sources"]}),
        "built_at": manifest["built_at"],
        "builder_version": manifest["builder_version"],
        "kg_ontology": manifest["kg_ontology"],
        "concepts": manifest["concepts"],
        "uris": [s["uri"] for s in manifest["sources"]],
        "sources": manifest["sources"],
        "sections": index["sections"],
    }


def restyle(skill_dir: Path) -> None:
    """Re-render SKILL.md and index.json from the files on disk."""
    meta = _meta_from_disk(skill_dir)
    sections = meta.pop("sections")
    (skill_dir / "SKILL.md").write_text(
        render_skill_md(meta, sections), encoding="utf-8"
    )
    write_index(skill_dir, meta, sections)
    write_sources_manifest(skill_dir, meta, sections)


def distill(skill_dir: Path) -> Path:
    """Write ``OVERVIEW.md``: each section's title and headings, built offline."""
    meta = _meta_from_disk(skill_dir)
    lines = [f"# {meta['name']} overview", "", meta["description"], ""]
    for section in meta["sections"]:
        lines.append(f"## {section['title']}")
        lines += [f"- {h}" for h in section.get("headings", [])[:6]]
        lines.append(f"Source: `{section['path']}`")
        lines.append("")
    target = skill_dir / "OVERVIEW.md"
    target.write_text("\n".join(lines), encoding="utf-8")
    return target
