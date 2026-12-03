"""The skill-graph pipeline: acquire sources, write a graph, keep it current."""

from __future__ import annotations

import datetime as _dt
import importlib.metadata
import shutil
from pathlib import Path
from typing import Any

from . import maintain
from .acquire import CrawlerFn, acquire
from .manifest import content_hash, source_entry, write_sources_manifest
from .models import AcquiredDoc, SourceSpec
from .ontology import extract_concepts, write_ontology_module
from .render import render_skill_md, write_index, write_reference


def builder_version() -> str:
    try:
        return importlib.metadata.version("universal-skills")
    except importlib.metadata.PackageNotFoundError:
        return "0.0.0"


def _now() -> str:
    return _dt.datetime.now(_dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _bump(version: str) -> str:
    major, minor, patch = (int(p) for p in version.split("."))
    return f"{major}.{minor}.{patch + 1}"


class SkillGraphPipeline:
    """Build, distill, restyle, check, refresh and rebuild skill graphs."""

    def __init__(self, crawler_fn: CrawlerFn | None = None) -> None:
        self.crawler_fn = crawler_fn

    def _acquire_all(
        self, specs: list[SourceSpec]
    ) -> list[tuple[SourceSpec, list[AcquiredDoc]]]:
        return [(spec, acquire(spec, self.crawler_fn)) for spec in specs]

    def build(
        self,
        name: str,
        specs: list[SourceSpec],
        out_dir: Path,
        *,
        description: str | None = None,
        max_file_kb: int = 50,
        concepts: bool = False,
        version: str = "1.0.0",
    ) -> dict[str, Any]:
        """Acquire every source and write the graph folder ``out_dir/name``."""
        acquired = self._acquire_all(specs)
        docs = [doc for _, batch in acquired for doc in batch]
        skill_dir = out_dir / name
        if skill_dir.exists():
            shutil.rmtree(skill_dir)
        sections = write_reference(docs, skill_dir / "reference", max_file_kb)
        stamp = _now()
        meta: dict[str, Any] = {
            "name": name,
            "version": version,
            "description": description or f"Reference documentation for {name}.",
            "kinds": sorted({s.kind for s in specs}),
            "uris": [s.uri for s in specs],
            "built_at": stamp,
            "builder_version": builder_version(),
            "kg_ontology": None,
            "concepts": [],
            "sources": [source_entry(s, batch, stamp) for s, batch in acquired],
        }
        if concepts and docs:
            root = out_dir.parent if out_dir.name == "skills" else out_dir
            module, meta["concepts"] = write_ontology_module(
                name, extract_concepts(docs), root
            )
            meta["kg_ontology"] = module.stem
        write_index(skill_dir, meta, sections)
        (skill_dir / "SKILL.md").write_text(
            render_skill_md(meta, sections), encoding="utf-8"
        )
        write_sources_manifest(skill_dir, meta, sections)
        return {
            "skill_dir": str(skill_dir),
            "file_count": len(sections),
            "version": version,
            "validation_errors": maintain.verify(skill_dir),
        }

    def distill(self, skill_dir: Path) -> Path:
        """Write the offline ``OVERVIEW.md`` of a built graph."""
        return maintain.distill(skill_dir)

    def restyle(self, skill_dir: Path) -> None:
        """Re-render SKILL.md and index.json without re-acquiring anything."""
        maintain.restyle(skill_dir)

    def status(self, skill_dir: Path) -> dict[str, Any]:
        """Compare the record with the files, and with a fresh read of each source."""
        manifest = maintain.read_json(skill_dir / "sources.json")
        stale = []
        for spec, recorded in zip(
            maintain.specs_from_manifest(skill_dir), manifest["sources"], strict=True
        ):
            current = content_hash(acquire(spec, self.crawler_fn))
            if current != recorded["content_hash"]:
                stale.append(spec.uri)
        problems = maintain.verify(skill_dir)
        state = "current" if not stale and not problems else "stale"
        return {
            "name": manifest["name"],
            "state": state,
            "stale_sources": stale,
            "problems": problems,
        }

    def rebuild(self, skill_dir: Path) -> dict[str, Any]:
        """Re-acquire the recorded sources and write the next patch version."""
        manifest = maintain.read_json(skill_dir / "sources.json")
        return self.build(
            skill_dir.name,
            maintain.specs_from_manifest(skill_dir),
            skill_dir.parent,
            version=_bump(manifest["skill_graph_version"]),
            concepts=bool(manifest["concepts"]),
        )

    def refresh(self, skill_dir: Path, *, force: bool = False) -> dict[str, Any]:
        """Rebuild only when a source changed (or ``force``); report what happened."""
        report = self.status(skill_dir)
        if report["stale_sources"] or force:
            return {"action": "rebuilt", **self.rebuild(skill_dir)}
        return {"action": "unchanged", "name": report["name"]}
