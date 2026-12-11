#!/usr/bin/env python3
"""Archival photograph fetch with a license ledger for the explainer-video skill.

Takes search results (a saved API response, or a live search with ``--query``)
and downloads only results whose license is free: public domain, CC0, CC BY
or CC BY-SA. Every downloaded photo records its source page, license, license
URL and artist in the shared asset ledger. Results with any other license, or
below the minimum width, are refused and the ledger records nothing for them.

The script never fabricates a browser user agent; it names this skill.

Usage:
  python scripts/fetch_archival.py --input project/photos.json --out project/assets
  python scripts/fetch_archival.py --query "harbor cranes 1960s" --out project/assets
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MIN_WIDTH = 1600
MAX_WORKERS = 3
FETCH_TIMEOUT = 30.0
RETRIES = 3
USER_AGENT = "explainer-video-skill/1.0 (local video production; respects media terms)"
SEARCH_URL = "https://commons.wikimedia.org/w/api.php"


class FetchError(RuntimeError):
    """A refusal with a recovery hint for the person running the CLI."""


def strip_markup(value: object) -> str:
    """Reduce an API metadata value to plain text for the ledger."""
    if isinstance(value, dict):
        value = value.get("value", "")
    if not isinstance(value, str):
        return ""
    text = re.sub(r"<[^>]+>", " ", value)
    return re.sub(r"\s+", " ", text).strip()


def license_kind(short_name: object) -> str | None:
    """Return the normalized free-license kind, or None when not free.

    Pure function: matches the license short name against the free allowlist
    (public domain, CC0, CC BY, CC BY-SA) and refuses every other license,
    including the non-commercial and no-derivatives variants that only look
    free.
    """
    if not isinstance(short_name, str):
        return None
    name = short_name.strip().lower()
    if name.startswith("cc by-sa"):
        return "CC BY-SA"
    if name == "cc by" or name.startswith("cc by "):
        return "CC BY"
    if name.startswith("cc0") or name == "cc-pddc":
        return "CC0"
    if name.startswith("public domain") or name.startswith("pd"):
        return "public domain"
    return None


def parse_results(raw: object) -> list[dict]:
    """Normalize a search response into per-result records.

    Accepts the search API's ``{"query": {"pages": ...}}`` shape or a bare
    list of records with the same fields. Refuses a response without image
    info, because the license cannot be verified without it.
    """
    if isinstance(raw, dict):
        pages = raw.get("query", {}).get("pages", {})
        if not isinstance(pages, dict) or not pages:
            raise FetchError(
                "the search response has no result pages; reword the query"
            )
        items = list(pages.values())
    elif isinstance(raw, list):
        items = raw
    else:
        raise FetchError("the search response is neither an object nor a list")
    out: list[dict] = []
    for item in items:
        if not isinstance(item, dict):
            raise FetchError("every search result must be an object")
        info_list = item.get("imageinfo")
        if not isinstance(info_list, list) or not info_list:
            raise FetchError(
                f"result {item.get('title', '?')!r} has no image info; "
                "the license cannot be verified"
            )
        info = info_list[0]
        if not isinstance(info, dict):
            raise FetchError("image info must be an object")
        meta = info.get("extmetadata") or {}
        out.append(
            {
                "title": str(item.get("title") or "").strip(),
                "url": str(info.get("url") or "").strip(),
                "page": str(info.get("descriptionurl") or item.get("fullurl") or "").strip(),
                "mime": str(info.get("mime") or "").strip(),
                "width": info.get("width"),
                "artist": strip_markup(meta.get("Artist")),
                "license": strip_markup(meta.get("LicenseShortName")),
                "license_url": strip_markup(meta.get("LicenseUrl")) or None,
            }
        )
    return out


def select_free(results: list[dict], min_width: int, limit: int) -> list[dict]:
    """Keep results that are images, large enough, and free-licensed."""
    if min_width < 1 or limit < 1:
        raise FetchError("--min-width and --limit must be positive")
    kept: list[dict] = []
    for result in results:
        if not result["mime"].startswith("image/"):
            continue
        if not isinstance(result["width"], int) or result["width"] < min_width:
            continue
        if license_kind(result["license"]) is None:
            continue
        if not result["url"].startswith(("http://", "https://")):
            continue
        kept.append(result)
        if len(kept) >= limit:
            break
    return kept


def ledger_entry(result: dict, file_name: str) -> dict:
    """The per-asset license record for the shared ledger."""
    return {
        "kind": "archival_photo",
        "title": result["title"],
        "file": file_name,
        "source": result["page"] or result["url"],
        "license": result["license"],
        "license_url": result["license_url"],
        "artist": result["artist"],
    }


def _download(url: str) -> bytes:
    last: Exception | None = None
    for attempt in range(RETRIES):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT) as response:
                return response.read()
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            last = exc
            time.sleep(0.5 * (2**attempt))
    raise FetchError(f"download failed for {url}: {last}")


def search_live(query: str, limit: int) -> object:
    """Run a live media search and return the raw response object."""
    if not query.strip():
        raise FetchError("--query needs a non-empty search text")
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrnamespace": "6",
            "gsrlimit": str(max(10, limit * 4)),
            "prop": "imageinfo",
            "iiprop": "url|mime|size|extmetadata",
            "format": "json",
        }
    )
    request = urllib.request.Request(
        f"{SEARCH_URL}?{params}", headers={"User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, json.JSONDecodeError) as exc:
        raise FetchError(f"the media search failed: {exc}") from exc


def append_ledger(ledger_path: Path, entries: list[dict]) -> None:
    """Merge photo records into the shared asset ledger, creating it if needed."""
    existing: list[dict] = []
    if ledger_path.is_file():
        try:
            loaded = json.loads(ledger_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                existing = loaded
        except json.JSONDecodeError:
            pass
    kept = [e for e in existing if e.get("kind") != "archival_photo"]
    kept.extend(entries)
    ledger_path.write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")


def slug(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned[:60] or "photo"


def run(args: argparse.Namespace) -> int:
    if args.input:
        path = Path(args.input)
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise FetchError(f"the search file is unreadable: {path}: {exc}") from exc
    else:
        raw = search_live(args.query or "", args.limit)
    results = parse_results(raw)
    kept = select_free(results, args.min_width, args.limit)
    if not kept:
        raise FetchError(
            "no free-licensed results at the minimum width; reword the query "
            "or lower --min-width (never bypass the license filter)"
        )
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    entries: list[dict] = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        for index, result in enumerate(kept):
            suffix = Path(urllib.parse.urlparse(result["url"]).path).suffix or ".jpg"
            file_name = f"{index:02d}-{slug(result['title'])}{suffix}"
            blob = _download(result["url"])
            image_path = out_dir / file_name
            image_path.write_bytes(blob)
            entries.append(ledger_entry(result, file_name))
            print(f"fetched {file_name} ({result['license']})", file=sys.stderr)
    append_ledger(out_dir / "ledger.json", entries)
    print(f"ledger -> {out_dir / 'ledger.json'}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", help="a saved search-results JSON file")
    source.add_argument("--query", help="a live media search text")
    parser.add_argument("--out-dir", required=True, help="assets output folder")
    parser.add_argument("--min-width", type=int, default=MIN_WIDTH,
                        help="minimum image width in pixels (default 1600)")
    parser.add_argument("--limit", type=int, default=5,
                        help="maximum photos to fetch (default 5)")
    args = parser.parse_args(argv)
    try:
        return run(args)
    except FetchError as exc:
        print(f"fetch_archival: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
