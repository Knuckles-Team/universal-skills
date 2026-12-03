"""The concept layer of a graph: an ontology module rooted in the engine core."""

from __future__ import annotations

from pathlib import Path

from .models import AcquiredDoc
from .render import slugify, title_of

BASE = "https://knuckles-team.github.io/ontology"
CORE = f"{BASE}/core"
ROOT_CLASS = f"{CORE}#Concept"


def ontology_iri(graph: str) -> str:
    return f"{BASE}/connector/skillgraph/{graph}"


def extract_concepts(docs: list[AcquiredDoc]) -> list[str]:
    """One concept per distinct document title, in document order."""
    seen: dict[str, None] = {}
    for doc in sorted(docs, key=lambda d: d.rel_path):
        seen[title_of(doc.text, Path(doc.rel_path).stem)] = None
    return list(seen)


def class_iri(graph: str, concept: str) -> str:
    name = "".join(p.title() for p in slugify(concept).split("-"))
    return f"{ontology_iri(graph)}#{name}"


def _literal(text: str) -> str:
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_ontology_module(
    graph: str, concepts: list[str], out_dir: Path
) -> tuple[Path, list[str]]:
    """Write ``ontology/<graph>.ttl``; each class extends a class of the engine core.

    The module declares no ``owl:imports``. Returns its path and the class IRIs.
    """
    iri = ontology_iri(graph)
    pairs = {class_iri(graph, concept): concept for concept in concepts}
    lines = [
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .",
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
        "",
        f"<{iri}> a owl:Ontology ; rdfs:label {_literal(graph)} .",
        "",
    ]
    for cls, concept in pairs.items():
        lines.append(f"<{cls}> a owl:Class ; rdfs:subClassOf <{ROOT_CLASS}> ;")
        lines.append(f"    rdfs:label {_literal(concept)} .")
    target = out_dir / "ontology" / f"{graph}.ttl"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return target, list(pairs)
