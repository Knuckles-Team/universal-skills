"""Write the reference corpus, the index and the SKILL.md of one graph."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

from .models import AcquiredDoc

_HEADING = re.compile(r"^(#{1,3}) +(.+?) *#*$", re.M)


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60] or "page"


def normalize(text: str) -> str:
    """Strip trailing blanks and end the text with exactly one newline."""
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    return "\n".join(lines).strip("\n") + "\n"


def title_of(text: str, fallback: str) -> str:
    match = re.search(r"^# +(.+)$", text, re.M)
    return match.group(1).strip() if match else fallback


def headings(text: str) -> list[str]:
    return [m.group(2) for m in _HEADING.finditer(text) if len(m.group(1)) > 1][:12]


def split_text(text: str, max_bytes: int) -> list[str]:
    """Split at H2 boundaries so no part exceeds ``max_bytes`` where it can."""
    if len(text.encode()) <= max_bytes:
        return [text]
    parts: list[str] = []
    current = ""
    for block in re.split(r"(?m)^(?=## )", text):
        if current and len((current + block).encode()) > max_bytes:
            parts.append(current)
            current = ""
        current += block
    return [*parts, current] if current else parts


def hashed_name(seed: str, used: set[str]) -> str:
    """A short hash of ``seed`` that is not in ``used``.

    The prefix is 8 characters, then 12, then 16. A seed seen more than three
    times is rehashed with a counter, so no two names ever collide.
    """
    for attempt in range(1024):
        text = seed if attempt == 0 else f"{seed}#{attempt}"
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        for length in (8, 12, 16):
            if digest[:length] not in used:
                used.add(digest[:length])
                return digest[:length]
    raise ValueError("hash prefixes exhausted")


def write_reference(
    docs: list[AcquiredDoc], ref_dir: Path, max_kb: int
) -> list[dict[str, Any]]:
    """Write each document as ``reference/<hash>.md``; return its index sections."""
    sections: list[dict[str, Any]] = []
    used: set[str] = set()
    ref_dir.mkdir(parents=True, exist_ok=True)
    for doc in sorted(docs, key=lambda d: d.rel_path):
        rel = Path(doc.rel_path)
        for part in split_text(normalize(doc.text), max_kb * 1024):
            title = title_of(part, rel.stem)
            target = ref_dir / f"{hashed_name(title, used)}.md"
            target.write_text(part, encoding="utf-8")
            sections.append(
                {
                    "path": target.relative_to(ref_dir.parent).as_posix(),
                    "title": title,
                    "group": rel.parent.as_posix(),
                    "url": "",
                    "bytes": target.stat().st_size,
                    "headings": headings(part),
                }
            )
    return sections


def write_index(
    skill_dir: Path, meta: dict[str, Any], sections: list[dict[str, Any]]
) -> None:
    groups: dict[str, int] = {}
    for section in sections:
        groups[section["group"]] = groups.get(section["group"], 0) + 1
    index = {
        "schema": "skill-graph-index/v1",
        "name": meta["name"],
        "skill_graph_version": meta["version"],
        "concepts": meta["concepts"],
        "source_url": ", ".join(meta["uris"]),
        "file_count": len(sections),
        "groups": dict(sorted(groups.items())),
        "sections": sections,
    }
    (skill_dir / "index.json").write_text(json.dumps(index, indent=2), encoding="utf-8")


def render_skill_md(meta: dict[str, Any], sections: list[dict[str, Any]]) -> str:
    """The SKILL.md: flat frontmatter, a short guide and a table of contents."""
    ontology = meta["kg_ontology"] or "null"
    front = [
        "---",
        f"name: {meta['name']}",
        "skill_type: graph",
        f"description: {meta['description']}",
        f"skill_graph_version: {meta['version']}",
        f"source_types: [{', '.join(meta['kinds'])}]",
        f"built_at: {meta['built_at']}",
        f"builder_version: {meta['builder_version']}",
        f"file_count: {len(sections)}",
        "index: index.json",
        f"kg_ontology: {ontology}",
        "---",
        "",
        f"# {meta['name']}",
        "",
        f"> {meta['description']}",
        "",
        "Look a topic up in the table of contents, open the `reference/` file",
        "and quote it. `index.json` is the machine-readable map and",
        "`sources.json` records provenance.",
        "",
        "## Table of Contents",
        "",
    ]
    front += [f"- [{s['title']}]({s['path']})" for s in sections]
    return "\n".join(front) + "\n"
