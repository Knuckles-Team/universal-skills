"""Inputs of a skill-graph build: what to read and what was read."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

#: The source kinds the builder acquires.
KINDS = ("web", "pdf", "office", "dir")


@dataclass
class SourceSpec:
    """One source: its kind, its URI or path, and per-source options."""

    kind: str
    uri: str
    options: dict[str, Any] = field(default_factory=dict)


@dataclass
class AcquiredDoc:
    """One markdown document read from a source."""

    rel_path: str
    text: str
    source_uri: str = ""
