"""The provenance record of a graph, ``sources.json``."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from .export import MANIFEST_NAME
from .models import AcquiredDoc, SourceSpec

SCHEMA = "skill-graph-sources/v1"


def digest(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def content_hash(docs: list[AcquiredDoc]) -> str:
    """One digest for a source's documents, independent of acquisition order."""
    joined = "\n".join(
        f"{d.rel_path}\n{d.text}" for d in sorted(docs, key=lambda d: d.rel_path)
    )
    return digest(joined.encode())


def source_entry(
    spec: SourceSpec, docs: list[AcquiredDoc], fetched_at: str
) -> dict[str, Any]:
    if spec.kind == "web":
        extractor = "crawler"
    elif spec.kind == "kg_query":
        extractor = "engine-export"
    else:
        extractor = "local-reader"
    return {
        "kind": spec.kind,
        "uri": spec.uri,
        "options": spec.options,
        "extractor": extractor,
        "fetched_at": fetched_at,
        "content_hash": content_hash(docs),
        "doc_count": len(docs),
    }


def file_entries(
    skill_dir: Path, sections: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    entries = []
    for section in sections:
        data = (skill_dir / section["path"]).read_bytes()
        entries.append(
            {"path": section["path"], "sha256": digest(data), "bytes": len(data)}
        )
    export = skill_dir / MANIFEST_NAME
    if export.is_file():
        data = export.read_bytes()
        entries.append(
            {"path": MANIFEST_NAME, "sha256": digest(data), "bytes": len(data)}
        )
    return entries


def write_sources_manifest(
    skill_dir: Path, meta: dict[str, Any], sections: list[dict[str, Any]]
) -> dict[str, Any]:
    """Write ``sources.json``: builder version, source records and file digests."""
    manifest = {
        "schema": SCHEMA,
        "name": meta["name"],
        "skill_graph_version": meta["version"],
        "built_at": meta["built_at"],
        "builder_version": meta["builder_version"],
        "kg_ontology": meta["kg_ontology"],
        "concepts": meta["concepts"],
        "sources": meta["sources"],
        "files": file_entries(skill_dir, sections),
        "stats": {"file_count": len(sections), "source_count": len(meta["sources"])},
    }
    (skill_dir / "sources.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    return manifest
