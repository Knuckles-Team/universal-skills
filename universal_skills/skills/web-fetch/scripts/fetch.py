#!/usr/bin/env python3
"""Forward one URL to the web-crawler skill with ``max_pages`` 1."""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="Fetch one page through web-crawler.")
    parser.add_argument("--url", required=True, help="Public HTTP(S) URL to fetch.")
    args = parser.parse_args()
    crawl = Path(__file__).resolve().parents[2] / "web-crawler" / "scripts" / "crawl.py"
    spec = importlib.util.spec_from_file_location("web_crawler_crawl", crawl)
    if spec is None or spec.loader is None:
        raise RuntimeError("crawler_unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return int(module.main(["--urls", args.url, "--max-pages", "1"]))


if __name__ == "__main__":
    raise SystemExit(main())
