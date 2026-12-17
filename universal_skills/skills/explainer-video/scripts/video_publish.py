#!/usr/bin/env python3
"""Publish a project video link: fill the README block only after the asset answers.

A repository's README holds an empty marked block until the `video-<version>`
release asset really answers. This tool requests the asset; on success it writes
the link between the markers and records the video URL in the registry file; when
the asset does not answer it empties the block and removes the registry URL, so a
README never links a video that is not published.

Usage:
  video_publish.py --repo <dir> --slug <owner/name> --tag video-0.1.0 [--registry ecosystem.json]
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

START = "<!-- video:start -->"
END = "<!-- video:end -->"


class PublishError(RuntimeError):
    pass


def asset_url(slug: str, tag: str) -> str:
    return f"https://github.com/{slug}/releases/download/{tag}/final.mp4"


def asset_answers(url: str, opener=None) -> bool:
    """True when the asset can really be fetched: a one-byte ranged GET that follows redirects."""
    open_ = opener or urllib.request.urlopen
    req = urllib.request.Request(url, headers={"Range": "bytes=0-0", "User-Agent": "video-publish"})
    try:
        with open_(req, timeout=30) as resp:
            return resp.status in (200, 206)
    except Exception:  # noqa: BLE001 - any failure means the video is not reachable
        return False


def fill_block(readme: str, url: str | None) -> str:
    """The README with the marked block holding the link (url) or empty (None)."""
    if START not in readme or END not in readme:
        raise PublishError("MISSING_MARKERS: the README has no video block")
    head, rest = readme.split(START, 1)
    _, tail = rest.split(END, 1)
    body = f"\nNarrated overview: [watch the video]({url})\n" if url else "\n"
    return head + START + body + END + tail


def set_registry_url(registry: Path, slug: str, url: str | None) -> int:
    """Set or remove `video_url` on every registry entry for this repository; returns the entries changed."""
    data = json.loads(registry.read_text(encoding="utf-8"))
    name = slug.split("/")[-1]
    changed = 0

    def walk(x):
        nonlocal changed
        if isinstance(x, dict):
            if x.get("name") == name or x.get("repo") == slug:
                if url:
                    if x.get("video_url") != url:
                        x["video_url"] = url
                        changed += 1
                elif "video_url" in x:
                    del x["video_url"]
                    changed += 1
            for y in x.values():
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)

    walk(data)
    if changed:
        registry.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return changed


def publish(repo: Path, slug: str, tag: str, registry: Path | None = None, opener=None) -> dict:
    url = asset_url(slug, tag)
    live = asset_answers(url, opener)
    readme = repo / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = fill_block(text, url if live else None)
    if new != text:
        readme.write_text(new, encoding="utf-8")
    changed = set_registry_url(registry, slug, url if live else None) if registry else 0
    return {"published": live, "url": url if live else None, "readme_changed": new != text, "registry_entries": changed}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", required=True)
    ap.add_argument("--slug", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--registry")
    args = ap.parse_args(argv)
    try:
        res = publish(Path(args.repo), args.slug, args.tag, Path(args.registry) if args.registry else None)
    except PublishError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
