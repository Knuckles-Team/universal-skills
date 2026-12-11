#!/usr/bin/env python3
"""Wide-bleed map tile stitching for the explainer-video skill.

Stitches slippy-map tiles for one or more maps, each with:

- Mercator latitude clamping and antimeridian column wrapping,
- a tile-count cap so a bad config cannot request unbounded tiles,
- optional wide-bleed margin so camera moves never expose a stitched edge,
- an attribution record per map in the meta file and the shared ledger.

The tile service is named by its key in ``SERVICES``; the script fetches with
an honest user agent, bounded workers, retries with backoff and a timeout.
Pillow is an optional dependency; the pure geometry functions need none.

Usage:
  python scripts/stitch_tiles.py --config project/maps.json --out project/assets
"""

from __future__ import annotations

import argparse
import io
import json
import math
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TILE_PX = 256
MAX_ZOOM = 19
MAX_TILES = 512
MAX_LAT = 85.05112878
MAX_WORKERS = 4
FETCH_TIMEOUT = 30.0
RETRIES = 3
USER_AGENT = "explainer-video-skill/1.0 (local video production; respects provider terms)"

SERVICES: dict[str, dict[str, str]] = {
    "imagery": {
        "url": (
            "https://server.arcgisonline.com/arcgis/rest/services/"
            "World_Imagery/MapServer/tile/{z}/{y}/{x}"
        ),
        "attribution": "Imagery courtesy of the tile provider under its terms of use.",
        "pattern": "zyx",
    },
    "relief": {
        "url": (
            "https://server.arcgisonline.com/arcgis/rest/services/"
            "World_Shaded_Relief/MapServer/tile/{z}/{y}/{x}"
        ),
        "attribution": "Shaded relief courtesy of the tile provider under its terms of use.",
        "pattern": "zyx",
    },
    "osm": {
        "url": "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
        "attribution": "© OpenStreetMap contributors, ODbL; keep the tile volume small.",
        "pattern": "zxy",
    },
}


class StitchError(RuntimeError):
    """A refusal with a recovery hint for the person running the CLI."""


def lon_to_tile_x(lon: float, zoom: int) -> float:
    return (lon + 180.0) / 360.0 * (2**zoom)


def lat_to_tile_y(lat: float, zoom: int) -> float:
    clamped = max(-MAX_LAT, min(MAX_LAT, lat))
    rad = math.radians(clamped)
    return (1.0 - math.asinh(math.tan(rad)) / math.pi) / 2.0 * (2**zoom)


def tile_grid(
    north: float,
    south: float,
    west: float,
    east: float,
    zoom: int,
    max_tiles: int = MAX_TILES,
) -> dict:
    """Compute the tile grid for a bounding box at ``zoom``.

    Pure function: clamps latitudes to the Mercator limit, wraps columns
    across the antimeridian when ``east < west``, and refuses a grid larger
    than ``max_tiles`` with the zoom and bounds values to change.
    """
    if not isinstance(zoom, int) or isinstance(zoom, bool):
        raise StitchError(f"zoom must be an integer, got {zoom!r}")
    if zoom < 0 or zoom > MAX_ZOOM:
        raise StitchError(f"zoom {zoom} is out of range 0-{MAX_ZOOM}")
    if not (-90.0 <= south <= north <= 90.0):
        raise StitchError(f"bounds are invalid: north={north}, south={south}")
    if not (-180.0 <= west <= 180.0 and -180.0 <= east <= 180.0):
        raise StitchError(f"bounds are invalid: west={west}, east={east}")
    n = 2**zoom
    x_west = lon_to_tile_x(west, zoom)
    x_east = lon_to_tile_x(east, zoom)
    wrap = x_east < x_west
    if wrap:
        x_east += n
    x0 = math.floor(x_west)
    x1 = math.ceil(x_east)
    y_top = lat_to_tile_y(north, zoom)
    y_bottom = lat_to_tile_y(south, zoom)
    y0 = max(0, math.floor(min(y_top, y_bottom)))
    y1 = min(n - 1, math.ceil(max(y_top, y_bottom)))
    cols = x1 - x0 + 1
    rows = y1 - y0 + 1
    if cols * rows > max_tiles:
        raise StitchError(
            f"grid is {cols}x{rows}={cols * rows} tiles, over the cap of "
            f"{max_tiles}; lower the zoom or shrink the bounding box"
        )
    return {
        "zoom": zoom,
        "x0": x0,
        "x1": x1,
        "y0": y0,
        "y1": y1,
        "cols": cols,
        "rows": rows,
        "wrap": wrap,
    }


def tile_url(service: str, zoom: int, x: int, y: int) -> str:
    """Build one tile URL, wrapping the column across the antimeridian."""
    if service not in SERVICES:
        raise StitchError(
            f"unknown tile service {service!r}; choose from {sorted(SERVICES)}"
        )
    spec = SERVICES[service]
    n = 2**zoom
    return spec["url"].format(z=zoom, x=x % n, y=y % n)


def _fetch_tile(url: str) -> bytes:
    last: Exception | None = None
    for attempt in range(RETRIES):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT) as response:
                return response.read()
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            last = exc
            time.sleep(0.5 * (2**attempt))
    raise StitchError(f"tile {url} failed after {RETRIES} attempts: {last}")


def fetch_tiles(grid: dict, service: str, bleed: int = 0) -> list[list[bytes]]:
    """Fetch the tile grid with bounded workers; rows are top to bottom."""
    if service not in SERVICES:
        raise StitchError(
            f"unknown tile service {service!r}; choose from {sorted(SERVICES)}"
        )
    n = 2**grid["zoom"]
    if bleed < 0 or bleed > 3:
        raise StitchError(f"bleed must be between 0 and 3 tiles, got {bleed}")
    x_lo = grid["x0"] - bleed
    x_hi = grid["x1"] + bleed
    y_lo = max(0, grid["y0"] - bleed)
    y_hi = min(n - 1, grid["y1"] + bleed)
    coords = [
        (row, col, x_lo + col, row)
        for row in range(y_lo, y_hi + 1)
        for col in range(x_hi - x_lo + 1)
    ]
    results: dict[tuple[int, int], bytes] = {}
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {
            (row, col): pool.submit(
                _fetch_tile, tile_url(service, grid["zoom"], x, row)
            )
            for row, col, x, _ in coords
        }
        for (row, col), future in futures.items():
            results[(row, col)] = future.result()
    rows: list[list[bytes]] = []
    for row in range(y_lo, y_hi + 1):
        rows.append([results[(row, col)] for col in range(x_hi - x_lo + 1)])
    return rows


def compose_grid(rows: list[list[bytes]], tile_px: int = TILE_PX) -> bytes:
    """Stitch fetched tiles into one PNG. Needs Pillow; imports it lazily."""
    try:
        from PIL import Image
    except ImportError as exc:
        raise StitchError(
            "Pillow is missing; install the explainer-video extra or run "
            "uv sync --extra explainer-video"
        ) from exc
    if not rows or not rows[0]:
        raise StitchError("no tiles to stitch")
    width = len(rows[0]) * tile_px
    height = len(rows) * tile_px
    canvas = Image.new("RGB", (width, height))
    for r, row in enumerate(rows):
        for c, blob in enumerate(row):
            tile = Image.open(io.BytesIO(blob))
            canvas.paste(tile.convert("RGB"), (c * tile_px, r * tile_px))
    buffer = io.BytesIO()
    canvas.save(buffer, format="PNG")
    return buffer.getvalue()


def normalize_configs(raw: object) -> list[dict]:
    """Accept a bare list or ``{"maps": [...]}``; validate each map entry."""
    maps = raw.get("maps") if isinstance(raw, dict) else raw
    if not isinstance(maps, list) or not maps:
        raise StitchError("the config needs a non-empty 'maps' list")
    out: list[dict] = []
    for index, item in enumerate(maps):
        if not isinstance(item, dict):
            raise StitchError(f"map {index} is not an object")
        name = str(item.get("name") or f"map{index}").strip()
        service = str(item.get("service") or "").strip()
        bounds = item.get("bounds")
        if service not in SERVICES:
            raise StitchError(
                f"map {name!r}: unknown service {service!r}; "
                f"choose from {sorted(SERVICES)}"
            )
        if (
            not isinstance(bounds, list)
            or len(bounds) != 4
            or not all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in bounds)
        ):
            raise StitchError(
                f"map {name!r}: bounds must be [west, south, east, north] numbers"
            )
        west, south, east, north = (float(v) for v in bounds)
        zoom = item.get("zoom")
        if not isinstance(zoom, int) or isinstance(zoom, bool):
            raise StitchError(f"map {name!r}: zoom must be an integer")
        bleed = item.get("bleed", 1)
        if not isinstance(bleed, int) or isinstance(bleed, bool) or not 0 <= bleed <= 3:
            raise StitchError(f"map {name!r}: bleed must be an integer 0-3")
        out.append(
            {
                "name": name,
                "service": service,
                "west": west,
                "south": south,
                "east": east,
                "north": north,
                "zoom": zoom,
                "bleed": bleed,
            }
        )
    return out


def append_ledger(ledger_path: Path, entries: list[dict]) -> None:
    """Merge map records into the shared asset ledger, creating it if needed."""
    existing: list[dict] = []
    if ledger_path.is_file():
        try:
            loaded = json.loads(ledger_path.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                existing = loaded
        except json.JSONDecodeError:
            pass
    kept = [e for e in existing if e.get("kind") != "map_tiles"]
    kept.extend(entries)
    ledger_path.write_text(json.dumps(kept, indent=2) + "\n", encoding="utf-8")


def build_map(cfg: dict) -> dict:
    """Stitch one configured map and return its meta record (network here)."""
    grid = tile_grid(
        cfg["north"], cfg["south"], cfg["west"], cfg["east"], cfg["zoom"]
    )
    rows = fetch_tiles(grid, cfg["service"], cfg["bleed"])
    png = compose_grid(rows)
    assets_name = f"{cfg['name']}.png"
    spec = SERVICES[cfg["service"]]
    inner_cols = grid["cols"]
    inner_rows = grid["rows"]
    meta = {
        "name": cfg["name"],
        "file": assets_name,
        "service": cfg["service"],
        "service_url": spec["url"],
        "attribution": spec["attribution"],
        "zoom": cfg["zoom"],
        "bounds": [cfg["west"], cfg["south"], cfg["east"], cfg["north"]],
        "bleed_tiles": cfg["bleed"],
        "bleed_px": cfg["bleed"] * TILE_PX,
        "inner_px": [inner_cols * TILE_PX, inner_rows * TILE_PX],
        "grid": [grid["cols"] + 2 * cfg["bleed"], grid["rows"] + 2 * cfg["bleed"]],
        "wrap": grid["wrap"],
        "tiles": (grid["cols"] + 2 * cfg["bleed"]) * (grid["rows"] + 2 * cfg["bleed"]),
    }
    return {"meta": meta, "png": png}


def run(args: argparse.Namespace) -> int:
    config_path = Path(args.config)
    try:
        raw = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise StitchError(f"the map config is unreadable: {config_path}: {exc}") from exc
    configs = normalize_configs(raw)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    metas: list[dict] = []
    ledger_entries: list[dict] = []
    for cfg in configs:
        built = build_map(cfg)
        meta = built["meta"]
        image_path = out_dir / meta["file"]
        image_path.write_bytes(built["png"])
        metas.append(meta)
        ledger_entries.append(
            {
                "kind": "map_tiles",
                "name": meta["name"],
                "source": meta["service_url"],
                "attribution": meta["attribution"],
                "zoom": meta["zoom"],
                "bounds": meta["bounds"],
                "tiles": meta["tiles"],
            }
        )
        print(f"stitched {meta['name']} -> {image_path}", file=sys.stderr)
    meta_path = out_dir / "maps_meta.json"
    meta_path.write_text(json.dumps({"maps": metas}, indent=2) + "\n", encoding="utf-8")
    append_ledger(out_dir / "ledger.json", ledger_entries)
    print(f"map meta -> {meta_path}", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", required=True, help="maps.json path")
    parser.add_argument("--out-dir", required=True, help="assets output folder")
    args = parser.parse_args(argv)
    try:
        return run(args)
    except StitchError as exc:
        print(f"stitch_tiles: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
