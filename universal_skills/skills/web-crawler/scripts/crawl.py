#!/usr/bin/env python3
"""Call the served ``research.web`` operation and print the cited Documents.

The skill holds no fetch, render, crawl or extraction code. One run sends one
``research.web`` call; a refusal prints its code and exits 2 with no fallback.
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import os
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

REFUSED = 2


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Search or fetch web pages through research.web."
    )
    parser.add_argument("--query", help="Search query (maps to query).")
    parser.add_argument("--urls", help="Comma-separated page URLs (maps to urls).")
    parser.add_argument(
        "--backend", choices=["webarchiver", "archivebox"], help="Fetch backend."
    )
    parser.add_argument(
        "--max-pages", type=int, help="Pages to store (maps to max_pages)."
    )
    parser.add_argument(
        "--output-dir", help="Write one markdown file per cited page here."
    )
    return parser


def operation_params(args: argparse.Namespace) -> dict[str, Any]:
    """Map the command-line arguments onto ``research.web`` parameters."""
    params: dict[str, Any] = {}
    if args.query:
        params["query"] = args.query
    if args.urls:
        params["urls"] = [u.strip() for u in args.urls.split(",") if u.strip()]
    if args.backend:
        params["backend"] = args.backend
    if args.max_pages:
        params["max_pages"] = args.max_pages
    return params


def _print_documents(documents: Sequence[Mapping[str, Any]]) -> None:
    for document in documents:
        print(f"{document['document_id']}\t{document['url']}")
        for citation in document.get("citations", ()):
            cite = (
                citation["chunk_id"],
                citation["retrieved_at"],
                citation["content_digest"],
            )
            print("  cite", *cite)


async def _write_pages(
    transport: Any, documents: Sequence[Mapping[str, Any]], out_dir: Path
) -> None:
    """Write each cited page as the stored chunk text of its Document."""
    from arbora.client.invoke import invoke

    out_dir.mkdir(parents=True, exist_ok=True)
    for document in documents:
        texts = []
        for citation in document.get("citations", ()):
            reply = await invoke(
                transport,
                "eg.graph.GetNodeProperties",
                {"node_id": citation["chunk_id"]},
            )
            texts.append(str(reply["result"]["properties"]["text"]))
        name = hashlib.sha256(str(document["url"]).encode()).hexdigest()[:8]
        (out_dir / f"{name}.md").write_text("\n\n".join(texts), encoding="utf-8")


async def run(args: argparse.Namespace) -> int:
    from arbora.client.http import HttpTransport, OperationError
    from arbora.client.invoke import invoke

    transport = HttpTransport(os.environ["ARBORA_URL"], os.environ["ARBORA_TOKEN"])
    try:
        reply = await invoke(transport, "research.web", operation_params(args))
        documents = reply["result"]["value"]["documents"]
        _print_documents(documents)
        if args.output_dir:
            await _write_pages(transport, documents, Path(args.output_dir))
    except OperationError as refused:
        print(f"refused: {refused.code}", file=sys.stderr)
        return REFUSED
    return 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if not (args.query or args.urls):
        parser.error("give --query or --urls")
    if not (os.environ.get("ARBORA_URL") and os.environ.get("ARBORA_TOKEN")):
        parser.error("set ARBORA_URL and ARBORA_TOKEN")
    return asyncio.run(run(args))


if __name__ == "__main__":
    raise SystemExit(main())
