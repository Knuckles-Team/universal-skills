#!/usr/bin/env python3
"""The catalog seam: where ontology parents come from, and the orphan check (US-CONNECTOR-BUILDER-R011.8).

Every generated ontology parent must be a class the catalog of the pinned medulla
release declares. The catalog is generated data the scion-sdk SDK ships
(``scion_sdk.ontology.core_catalog``, compiled from the medulla source at the
pinned tag); the scaffold never carries a hand-written class list. ``--catalog
<path>`` reads another catalog document instead: the tests use a small fixture,
and a maintainer whose SDK predates the shipped catalog passes a regenerated
document.

Before a tree is written the scaffold parses every generated ``ontology/*.ttl``
with rdflib and refuses a file that does not parse (ONTOLOGY_PARSE) or a class with no
``rdfs:subClassOf`` path to a class the catalog declares (ORPHAN_CLASS) — the
engine's orphan rule, checked at generation time so a broken pack never reaches
a push.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

#: The namespace the dual-parent pattern rolls up onto.
CORE_NAMESPACE = "https://knuckles-team.github.io/ontology/core#"
#: The second parent every generated class carries.
CONCEPT = "Concept"


class CatalogError(ValueError):
    """The catalog or an ontology refuses; `code` is a stable refusal code."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


@dataclass(frozen=True)
class Catalog:
    """The declared class set of one medulla release."""

    version: str
    classes: frozenset[str]

    def declares(self, iri: str) -> bool:
        return iri in self.classes

    @staticmethod
    def local(iri: str) -> str:
        return iri.rsplit("#", 1)[-1]

    def resolve(self, parent: str) -> str:
        """One parent the recipe or brief names -> the catalog IRI, or PARENT_UNDECLARED.

        A full IRI must be declared. A local name must name exactly one declared
        class. The scaffold never guesses a parent.
        """
        if "#" in parent or "://" in parent:
            if parent in self.classes:
                return parent
            raise CatalogError(
                "PARENT_UNDECLARED",
                f"the catalog of medulla {self.version} does not declare {parent}",
            )
        matches = sorted(i for i in self.classes if self.local(i) == parent)
        if len(matches) == 1:
            return matches[0]
        if not matches:
            raise CatalogError(
                "PARENT_UNDECLARED",
                f"the catalog of medulla {self.version} does not declare {parent}",
            )
        raise CatalogError(
            "PARENT_UNDECLARED",
            f"{parent} names {len(matches)} declared classes; pass the full IRI",
        )


def _document(raw: object, where: str) -> Catalog:
    """One catalog document in the shipped shape: version, source and class IRIs."""
    if not isinstance(raw, dict):
        raise CatalogError("CATALOG_INVALID", f"{where} is not a catalog document")
    version, source, classes = raw.get("medulla_version"), raw.get("source"), raw.get("classes")
    if not isinstance(version, str) or not isinstance(source, str):
        raise CatalogError("CATALOG_INVALID", f"{where} holds no medulla version or source")
    if not isinstance(classes, list) or not classes or not all(isinstance(i, str) for i in classes):
        raise CatalogError("CATALOG_INVALID", f"{where} holds no class IRIs; regenerate it")
    return Catalog(version, frozenset(classes))


def load(path: Path | None = None) -> Catalog:
    """The declared class set: the installed SDK's catalog, or a `--catalog` document."""
    if path is not None:
        try:
            raw: object = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise CatalogError("CATALOG_INVALID", f"{path} does not load: {exc}") from exc
        return _document(raw, str(path))
    try:
        from scion_sdk.ontology import core_catalog
    except ImportError as exc:
        raise CatalogError(
            "CATALOG_UNAVAILABLE",
            "the installed scion-sdk ships no ontology.core_catalog; upgrade the SDK "
            "or pass --catalog <path>",
        ) from exc
    try:
        return Catalog(core_catalog.catalog_medulla_version(), frozenset(core_catalog.declared_classes()))
    except ValueError as exc:
        raise CatalogError("CATALOG_INVALID", str(exc)) from exc


def parents_for(catalog: Catalog, specific: str | None) -> tuple[str, ...]:
    """The `rdfs:subClassOf` parents of one generated class, as Turtle terms.

    The specific parent the recipe or brief names, plus `core:Concept` as the
    second parent — one term when both are the same class. Both come from the
    catalog; a parent the catalog does not declare refuses (PARENT_UNDECLARED).
    """
    concept = catalog.resolve(CONCEPT)
    if specific is None:
        return ("core:" + Catalog.local(concept),)
    resolved = catalog.resolve(specific)
    if not resolved.startswith(CORE_NAMESPACE):
        raise CatalogError(
            "PARENT_UNDECLARED",
            f"{specific} is declared in another namespace; the dual-parent pattern "
            "rolls up onto core classes — pass a core parent or the full core IRI",
        )
    if resolved == concept:
        return ("core:" + Catalog.local(concept),)
    return ("core:" + Catalog.local(resolved), "core:" + Catalog.local(concept))


def _ontology_files(files: dict[str, str]) -> list[tuple[str, str]]:
    return [(rel, text) for rel, text in sorted(files.items()) if rel.endswith(".ttl") and "/ontology/" in f"/{rel}"]


def check_ontologies(files: dict[str, str], catalog: Catalog) -> None:
    """The engine orphan rule over a finished tree: parse, then close onto the catalog.

    Every ``ontology/*.ttl`` of `files` must parse with rdflib (ONTOLOGY_PARSE),
    and every class it declares must reach a class the catalog declares through
    ``rdfs:subClassOf``, directly or through other declared classes
    (ORPHAN_CLASS). Nothing is written until this passes.
    """
    from rdflib import Graph
    from rdflib.namespace import OWL, RDF, RDFS

    for rel, text in _ontology_files(files):
        graph = Graph()
        try:
            graph.parse(data=text, format="turtle")
        except Exception as exc:  # rdflib raises its own parse errors
            raise CatalogError("ONTOLOGY_PARSE", f"{rel} does not parse: {str(exc)[:200]}") from exc
        declared = {str(s) for s in graph.subjects(RDF.type, OWL.Class)}
        parents: dict[str, set[str]] = {}
        for s, _p, o in graph.triples((None, RDFS.subClassOf, None)):
            parents.setdefault(str(s), set()).add(str(o))
        linked: set[str] = set()
        while True:
            newly = {
                cls
                for cls in declared - linked
                if cls in catalog.classes
                or any(p in catalog.classes or p in linked for p in parents.get(cls, ()))
            }
            if not newly:
                break
            linked |= newly
        orphans = sorted(Catalog.local(c) for c in declared - linked)
        if orphans:
            raise CatalogError(
                "ORPHAN_CLASS",
                f"{rel} declares {', '.join(orphans)} with no rdfs:subClassOf path "
                f"to a class the catalog of medulla {catalog.version} declares",
            )
