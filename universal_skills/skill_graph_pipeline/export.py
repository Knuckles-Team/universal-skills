"""The engine export of one subgraph: the typed-property manifest and its corpus.

The served engine's subgraph wire carries ``id``, ``source``, ``target`` and
``properties`` only. The export manifest surfaces ``type``, ``name``,
``source_url`` and ``rel_type`` from the engine's own property conventions
(``type``/``node_type``/``label``, ``name``, ``source_url``, ``relationship``);
an entry the subgraph does not populate keeps an empty string or an empty map,
because the builder never infers a property the subgraph did not have. The
markdown corpus stays the human carrier; the manifest is the machine carrier.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

#: The served operation the export reads, and the schema of its manifest.
SUBGRAPH_OP = "eg.graph.GetSubgraph"
EXPORT_SCHEMA = "skill-graph-export/v1"
MANIFEST_NAME = "export-manifest.json"

#: Reads one subgraph from the engine by node id: the injectable seam of
#: :meth:`SkillGraphPipeline.distill`, standing in for the served read.
SubgraphFn = Callable[[list[str]], Mapping[str, Any]]

_TYPE_KEYS = ("type", "node_type", "label")
_UNSAFE = re.compile(r"[^A-Za-z0-9._-]+")


def engine_subgraph(node_ids: list[str]) -> dict[str, Any]:
    """Read one subgraph from the served engine through the arbora client."""
    try:
        from arbora.client.http import HttpTransport
        from arbora.client.invoke import invoke
    except ImportError as error:
        raise RuntimeError(
            "the engine export needs the arbora client; install it "
            "or pass the pipeline a subgraph_fn"
        ) from error
    url = os.environ.get("ARBORA_URL")
    token = os.environ.get("ARBORA_TOKEN")
    if not url or not token:
        raise RuntimeError("set ARBORA_URL and ARBORA_TOKEN to read the engine")
    transport = HttpTransport(url, token)
    reply = asyncio.run(invoke(transport, SUBGRAPH_OP, {"node_ids": list(node_ids)}))
    result = reply.get("result") or {}
    return {"nodes": result.get("nodes") or [], "edges": result.get("edges") or []}


def _text(properties: Mapping[str, Any], *keys: str) -> str:
    for key in keys:
        value = properties.get(key)
        if isinstance(value, str):
            return value
    return ""


def _properties(value: Any, what: str) -> dict[str, Any]:
    """The typed properties as a JSON map, refusing ``what`` by name."""
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise ValueError(f"{what}: properties are not a JSON object")
    try:
        json.dumps(value)
    except TypeError as error:
        raise ValueError(f"{what}: properties are not JSON-serializable") from error
    return value


def node_entry(node: Mapping[str, Any]) -> dict[str, Any]:
    """One subgraph node as a manifest entry, its properties verbatim."""
    node_id = str(node.get("id", ""))
    properties = _properties(node.get("properties"), f"node {node_id}")
    return {
        "id": node_id,
        "type": _text(properties, *_TYPE_KEYS),
        "name": _text(properties, "name"),
        "source_url": _text(properties, "source_url"),
        "properties": properties,
    }


def edge_entry(edge: Mapping[str, Any]) -> dict[str, Any]:
    """One subgraph edge as a manifest entry, its properties verbatim."""
    source, target = str(edge.get("source", "")), str(edge.get("target", ""))
    properties = _properties(edge.get("properties"), f"edge {source}->{target}")
    return {
        "source": source,
        "target": target,
        "rel_type": _text(properties, "relationship"),
        "properties": properties,
    }


def build_manifest(subgraph: Mapping[str, Any]) -> dict[str, Any]:
    """The export manifest of one subgraph; a bad node refuses it by name."""
    return {
        "schema": EXPORT_SCHEMA,
        "nodes": [node_entry(node) for node in subgraph.get("nodes") or []],
        "edges": [edge_entry(edge) for edge in subgraph.get("edges") or []],
    }


def document_rel_path(node_id: str) -> str:
    """The corpus path of one node: flat, portable and derived from its id."""
    stem = _UNSAFE.sub("-", node_id).strip("-")[:80] or "node"
    return f"nodes/{stem}.md"


def node_document(node: Mapping[str, Any], entry: Mapping[str, Any]) -> str:
    """One node as markdown: the human carrier of the export."""
    lines = [f"# {entry['name'] or entry['id']}", "", f"- node id: `{entry['id']}`"]
    if entry["type"]:
        lines.append(f"- type: {entry['type']}")
    if entry["source_url"]:
        lines.append(f"- source: {entry['source_url']}")
    properties = entry["properties"]
    if properties:
        lines += ["", "## Properties", "", "```json"]
        lines += json.dumps(dict(sorted(properties.items())), indent=2).splitlines()
        lines.append("```")
    return "\n".join(lines) + "\n"


def write_export_manifest(skill_dir: Path, manifest: Mapping[str, Any]) -> None:
    """Write ``export-manifest.json`` into a graph directory."""
    (skill_dir / MANIFEST_NAME).write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
