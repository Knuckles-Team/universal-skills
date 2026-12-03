"""Read each source kind into markdown documents."""

from __future__ import annotations

import csv
from collections.abc import Callable
from pathlib import Path

from .models import AcquiredDoc, SourceSpec

CrawlerFn = Callable[[SourceSpec], list[AcquiredDoc]]
TEXT_SUFFIXES = {".md", ".markdown", ".txt"}


def _csv_markdown(path: Path) -> str:
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        return f"# {path.stem}\n"
    header, body = rows[0], rows[1:]
    lines = [f"# {path.stem}", "", "| " + " | ".join(header) + " |"]
    lines.append("|" + "---|" * len(header))
    lines += ["| " + " | ".join(row) + " |" for row in body]
    return "\n".join(lines) + "\n"


def _pdf_markdown(path: Path) -> str:
    import pymupdf4llm

    return str(pymupdf4llm.to_markdown(str(path)))


def _office_markdown(path: Path) -> str:
    try:
        from markitdown import MarkItDown
    except ImportError as exc:
        raise RuntimeError("office sources need the markitdown package") from exc
    return str(MarkItDown().convert(str(path)).text_content)


def _convert_file(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in TEXT_SUFFIXES:
        return path.read_text(encoding="utf-8", errors="replace")
    if suffix == ".csv":
        return _csv_markdown(path)
    if suffix == ".pdf":
        return _pdf_markdown(path)
    return _office_markdown(path)


def _local_docs(spec: SourceSpec) -> list[AcquiredDoc]:
    root = Path(spec.uri).expanduser()
    if not root.exists():
        raise FileNotFoundError(f"source not found: {spec.uri}")
    if root.is_file():
        return [AcquiredDoc(root.name, _convert_file(root), spec.uri)]
    files = sorted(p for p in root.rglob("*") if p.suffix.lower() in TEXT_SUFFIXES)
    return [
        AcquiredDoc(p.relative_to(root).as_posix(), _convert_file(p)) for p in files
    ]


def acquire(spec: SourceSpec, crawler_fn: CrawlerFn | None = None) -> list[AcquiredDoc]:
    """Read one source; a web source goes through ``crawler_fn``, never fetched here."""
    if spec.kind == "web":
        if crawler_fn is None:
            raise RuntimeError("web sources need a crawler function")
        return crawler_fn(spec)
    if spec.uri.startswith(("http://", "https://")):
        raise ValueError(
            "download the document first; the builder reads local files only"
        )
    return _local_docs(spec)
