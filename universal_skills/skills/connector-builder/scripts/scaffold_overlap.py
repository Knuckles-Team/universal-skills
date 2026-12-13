#!/usr/bin/env python3
"""The overlap search: the fleet already covers some domains and classes (US-CONNECTOR-BUILDER-R020.9).

Owner rule "fewest connectors": overlapping sources share one connector. Before
a brief renders, the search reads the workspace manifest the `--workspace` path
names — the repository-manager seed shape, connector repositories with their
descriptions — and matches the brief against the fleet the manifest holds:

* a record class an existing connector's description already names as a class
  it serves refuses (`OVERLAP_COVERED`), or
* a creative domain whose every token the existing connector's repository name
  already holds refuses (`OVERLAP_COVERED`),

naming the covering connector and offering the extension path: extend that
connector instead of scaffolding a new repository. A manifest that does not
load refuses with `OVERLAP_UNAVAILABLE` — the search refuses to guess. The
core catalog keeps its own role (US-CONNECTOR-BUILDER-R020.5): it validates
the parents and marks the generic core classes, which every connector may roll
up onto and no connector covers uniquely, so they are no overlap signal.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

#: A class-like token of a manifest description: a capitalized word of three
#: letters or more; a CamelCase compound counts as one token.
_CLASS_RE = re.compile(r"\b[A-Z][A-Za-z0-9]{2,}\b")
#: A name join: kebab and underscore separate the tokens of a repository name.
_NAME_SPLIT_RE = re.compile(r"[-_]")
#: A word of the lower-cased repository name.
_WORD_RE = re.compile(r"[a-z0-9]+")
#: A domain token short enough to be noise: two letters name nothing.
_MIN_TOKEN = 3


class OverlapError(ValueError):
    """The overlap search refuses; `code` is a stable refusal code (OVERLAP_*)."""

    def __init__(self, code: str, detail: str = "") -> None:
        self.code = code
        super().__init__(f"{code}: {detail}" if detail else code)


@dataclass(frozen=True)
class _Connector:
    """One connector repository of the workspace manifest."""

    name: str
    words: frozenset[str]
    classes: frozenset[str]


def _repository_name(url: object) -> str:
    """The repository name of one manifest entry, without the git suffix."""
    text = str(url or "").rstrip("/")
    name = text.rsplit("/", 1)[-1]
    if name.endswith(".git"):
        name = name[: -len(".git")]
    return name


def _connector(entry: object) -> _Connector | None:
    """One repository entry of a `connectors:` section."""
    if not isinstance(entry, dict):
        return None
    name = _repository_name(entry.get("url"))
    if not name:
        return None
    description = str(entry.get("description") or "")
    return _Connector(
        name=name,
        words=frozenset(_WORD_RE.findall(name.lower())),
        classes=frozenset(_CLASS_RE.findall(description)),
    )


def _collect_connectors(node: object, found: list[_Connector]) -> None:
    """Walk the manifest tree; every `connectors:` section holds repository entries."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "connectors" and isinstance(value, dict):
                repositories = value.get("repositories")
                if isinstance(repositories, list):
                    for entry in repositories:
                        connector = _connector(entry)
                        if connector is not None:
                            found.append(connector)
            else:
                _collect_connectors(value, found)
    elif isinstance(node, list):
        for item in node:
            _collect_connectors(item, found)


def load_manifest(path: Path) -> list[_Connector]:
    """The connectors of one workspace manifest; a manifest that does not load refuses."""
    try:
        import yaml
    except ImportError:
        raise OverlapError("OVERLAP_UNAVAILABLE", f"{path}: PyYAML is not installed") from None
    try:
        raw: object = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        raise OverlapError("OVERLAP_UNAVAILABLE", f"{path}: {error}") from None
    except yaml.YAMLError as error:
        raise OverlapError("OVERLAP_UNAVAILABLE", f"{path}: {error}") from None
    if not isinstance(raw, dict):
        raise OverlapError("OVERLAP_UNAVAILABLE", f"{path} is not a workspace manifest")
    found: list[_Connector] = []
    _collect_connectors(raw, found)
    return found


def require_free(workspace: Path | None, creative: str, record_classes: tuple[str, ...]) -> None:
    """The overlap search: refuse when an existing connector already covers the brief.

    `creative` is the brief's creative name and `record_classes` the class names
    the brief's records declare. Every refusal names the covering connector and
    the extension path; nothing is written before the search passes.
    """
    if workspace is None:
        raise OverlapError(
            "OVERLAP_UNAVAILABLE",
            "the brief step searches the workspace manifest; "
            "pass --workspace <path to the workspace manifest> (owner rule: fewest connectors)",
        )
    connectors = load_manifest(workspace)
    tokens = [token for token in _NAME_SPLIT_RE.split(creative.lower()) if len(token) >= _MIN_TOKEN]
    for connector in connectors:
        held = [cls for cls in record_classes if cls in connector.classes]
        if held:
            raise OverlapError(
                "OVERLAP_COVERED",
                f"{connector.name} already serves the class(es) {', '.join(held)} (workspace "
                f"manifest); extend {connector.name} — add the operations, sources and records "
                "there — instead of scaffolding a new repository (owner rule: fewest connectors)",
            )
        if tokens and all(token in connector.words for token in tokens):
            raise OverlapError(
                "OVERLAP_COVERED",
                f"{connector.name} already covers the {creative} domain (workspace manifest); "
                f"extend {connector.name} instead of scaffolding a new repository "
                "(owner rule: fewest connectors)",
            )
