#!/usr/bin/env python3
"""Thin CLI over the skill-graph pipeline of this repository.

It translates the command line into :class:`SourceSpec` inputs, hands them to
:class:`SkillGraphPipeline`, then flattens the written ``reference/`` tree into
hash-named files. Web pages come from the ``web-crawler`` skill, which calls the
served ``research.web`` operation; the builder holds no HTTP client. With
``--node-ids`` it distills one engine subgraph instead: the graph directory
gains an ``export-manifest.json`` whose typed properties round-trip back into
the engine as a pack. It writes the offline corpus only: the engine imports a
finished graph as a pack.
"""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from universal_skills.skill_graph_pipeline import (
        AcquiredDoc,
        SkillGraphPipeline,
        SourceSpec,
    )
    from universal_skills.skill_graph_pipeline.render import hashed_name
except ImportError:  # standalone run from a checkout
    sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
    from universal_skills.skill_graph_pipeline import (
        AcquiredDoc,
        SkillGraphPipeline,
        SourceSpec,
    )
    from universal_skills.skill_graph_pipeline.render import hashed_name
from universal_skills.skill_utilities import portable_name as _portable_name
from universal_skills.skill_utilities import portable_relpath as _portable_relpath


def _flatten_reference_tree(skill_dir: Path) -> None:
    """Rewrite a just-built skill-graph's ``reference/`` into a FLAT, portable
    layout: ``reference/<hash>.md``, so on-disk names stay short and
    Windows/macOS-safe for FUTURE crawls (existing skill-graphs are migrated
    separately, not by this function).

    The pipeline writes hash-named files already; this runs immediately after
    ``build()`` and also normalizes any nested layout, so it is safe to repeat:
    * moves every ``reference/**/*.md`` to ``reference/<hash>.md`` where
      ``hash = sha256(seed)[:8]`` (extended to ``[:12]``/``[:16]`` on collision),
      seeded on the section's source URL when known, else its title/path;
    * keeps the human ``title``/``group``/``url`` in ``index.json``'s
      ``sections[]`` entries (the file reference becomes the hashed name);
    * keeps ``sources.json``'s ``files[].path`` and the ``SKILL.md`` Table of
      Contents links in sync with the renamed files.
    """
    ref = skill_dir / "reference"
    index_path = skill_dir / "index.json"
    if not ref.is_dir() or not index_path.exists():
        return
    index = json.loads(index_path.read_text(encoding="utf-8"))
    top_source_url = index.get("source_url") or ""
    single_url = top_source_url if top_source_url and "," not in top_source_url else ""

    used_hashes: set[str] = set()
    path_map: dict[str, str] = {}
    sections = index.get("sections") or []
    for section in sections:
        old_rel = section.get("path", "")
        old_file = skill_dir / old_rel
        if not old_file.is_file():
            continue
        seed = section.get("url") or section.get("title") or old_rel
        chosen = hashed_name(seed, used_hashes)
        new_rel = _portable_relpath(["reference", f"{chosen}.md"], max_total=140)
        new_file = skill_dir / new_rel
        new_file.parent.mkdir(parents=True, exist_ok=True)
        if old_file.resolve() != new_file.resolve():
            shutil.move(str(old_file), str(new_file))
        path_map[old_rel] = new_rel
        section["path"] = new_rel
        if not section.get("url"):
            section["url"] = single_url

    index["sections"] = sections
    groups: dict[str, int] = {}
    for s in sections:
        groups[s.get("group", ".")] = groups.get(s.get("group", "."), 0) + 1
    index["groups"] = dict(sorted(groups.items()))
    index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")

    # Remove now-empty subdirectories left under reference/ by the flatten.
    for d in sorted((p for p in ref.rglob("*") if p.is_dir()), reverse=True):
        try:
            d.rmdir()
        except OSError:
            pass

    # Keep sources.json's file listing (content unchanged; only the path moved).
    sources_path = skill_dir / "sources.json"
    if sources_path.exists():
        manifest = json.loads(sources_path.read_text(encoding="utf-8"))
        for f in manifest.get("files", []):
            f["path"] = path_map.get(f["path"], f["path"])
        sources_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Repoint reference/ links inside SKILL.md's rendered Table of Contents.
    skill_md = skill_dir / "SKILL.md"
    if skill_md.exists() and path_map:
        text = skill_md.read_text(encoding="utf-8")
        for old_rel, new_rel in path_map.items():
            text = text.replace(f"]({old_rel})", f"]({new_rel})")
        skill_md.write_text(text, encoding="utf-8")


_DOC_EXTS = (".pdf", ".docx", ".pptx", ".xlsx", ".csv")


def _crawl_script() -> Path:
    """Resolve the web-crawler skill's script."""
    # .../universal_skills/skills/skill-graph-builder/scripts/generate_skill.py
    pkg_root = Path(__file__).resolve().parents[3]  # universal_skills/
    return pkg_root / "skills" / "web-crawler" / "scripts" / "crawl.py"


def _make_crawler_fn():
    """Build a pipeline ``crawler_fn`` that runs the web-crawler skill script."""
    crawl_script = _crawl_script()

    def crawler_fn(spec: SourceSpec) -> list[AcquiredDoc]:
        if not crawl_script.exists():
            raise RuntimeError(f"web-crawler not found at {crawl_script}")
        tmp = Path(tempfile.mkdtemp(prefix="sg_crawl_"))
        try:
            cmd = [
                sys.executable,
                str(crawl_script),
                "--urls",
                spec.uri,
                "--max-pages",
                str(int(spec.options.get("max_pages", 1000))),
                "--output-dir",
                str(tmp),
            ]
            subprocess.run(cmd, check=True)
            return [
                AcquiredDoc(
                    rel_path=p.relative_to(tmp).as_posix(),
                    text=p.read_text(encoding="utf-8", errors="replace"),
                    source_uri=spec.uri,
                )
                for p in sorted(tmp.rglob("*.md"))
            ]
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    return crawler_fn


def _classify_sources(source_input: str, max_depth: int) -> list[SourceSpec]:
    """Map the comma-separated source arg into typed :class:`SourceSpec` inputs."""
    specs: list[SourceSpec] = []
    for raw in (s.strip() for s in (source_input or "").split(",")):
        if not raw:
            continue
        low = raw.lower().split("?")[0]
        if raw.startswith("http"):
            if low.endswith(_DOC_EXTS):
                kind = "pdf" if low.endswith(".pdf") else "office"
                specs.append(SourceSpec(kind, raw))
            else:
                specs.append(SourceSpec("web", raw, {"max_depth": max_depth}))
            continue
        path = Path(raw)
        if path.is_file() and path.suffix.lower() in _DOC_EXTS:
            kind = "pdf" if path.suffix.lower() == ".pdf" else "office"
            specs.append(SourceSpec(kind, raw))
        else:
            specs.append(SourceSpec("dir", raw))
    return specs


def _resolve_out_dir(
    target_type: str, output_dir: str | None, root: Path | None = None
) -> Path:
    """Compute the PARENT directory the skill-graph <name>/ folder is written under."""
    if output_dir:
        return Path(output_dir)
    pkg_root = root or Path(__file__).resolve().parents[3]  # universal_skills/
    if target_type == "skills":
        return pkg_root
    # pkg_root.parent.parent holds the sibling skill-graphs checkout.
    repo = pkg_root.parent.parent / "skill-graphs" / "skill_graphs" / "skills"
    if repo.is_dir():
        return repo
    cache = Path.home() / ".cache" / "universal-skills" / "skill-graphs"
    cache.mkdir(parents=True, exist_ok=True)
    return cache


def generate_skill(
    source_input: str,
    skill_name: str,
    description: str | None = None,
    max_depth: int = 2,
    target_type: str = "skill-graphs",
    max_file_kb: int = 50,
    output_dir: str | None = None,
    max_pages: int = 1000,
    concepts: bool = False,
    node_ids: str | None = None,
    graph_name: str | None = None,
):
    if graph_name:
        skill_name = graph_name
    elif not skill_name.endswith("-docs"):
        skill_name = f"{skill_name}-docs"
        print(f"Enforcing naming convention: renamed skill to {skill_name}")
    skill_name = _portable_name(skill_name)
    out_dir = _resolve_out_dir(target_type, output_dir)

    if node_ids:
        ids = [part.strip() for part in node_ids.split(",") if part.strip()]
        if not ids:
            raise SystemExit("--node-ids names at least one engine node")
        result = SkillGraphPipeline().distill(
            skill_name, ids, out_dir, description=description
        )
        print(
            f"Distilled skill graph from the engine: "
            f"{result['file_count']} files, v{result['version']}"
        )
        if result["validation_errors"]:
            print(
                f"{len(result['validation_errors'])} validation issue(s); details omitted"
            )
        return result

    specs = _classify_sources(source_input, max_depth)
    if not specs:
        raise SystemExit("provide a source (URL, directory or file)")
    for s in specs:
        if s.kind == "web":
            s.options["max_pages"] = max_pages

    pipe = SkillGraphPipeline(crawler_fn=_make_crawler_fn())
    print(f"Building a skill graph from {len(specs)} configured source(s)")
    result = pipe.build(
        skill_name,
        specs,
        out_dir,
        description=description,
        max_file_kb=max_file_kb,
        concepts=concepts,
    )
    _flatten_reference_tree(Path(result["skill_dir"]))
    print(f"Built skill graph: {result['file_count']} files, v{result['version']}")
    if result["validation_errors"]:
        print(
            f"{len(result['validation_errors'])} validation issue(s); details omitted"
        )
    return result


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Build a standardized agent skill-graph from a website, "
        "PDF/Office file or a local directory of markdown."
    )
    parser.add_argument(
        "source",
        nargs="?",
        default="",
        help="Comma-separated URLs, files or directories.",
    )
    parser.add_argument("skill_name", nargs="?", default="", help="Name of the skill (kebab-case).")
    parser.add_argument(
        "--graph-name",
        default=None,
        help="Exact graph name, used as given with no -docs suffix.",
    )
    parser.add_argument("--description", help="Optional description for the skill.")
    parser.add_argument(
        "--max-depth", type=int, default=2, help="Recorded crawl depth."
    )
    parser.add_argument(
        "--target-type", choices=["skills", "skill-graphs"], default="skill-graphs"
    )
    parser.add_argument("--max-file-kb", type=int, default=50, help="Split threshold.")
    parser.add_argument("--output-dir", default=None, help="Output parent directory.")
    parser.add_argument(
        "--max-pages", type=int, default=1000, help="Pages per web source."
    )
    parser.add_argument(
        "--concepts",
        action="store_true",
        help="Also write the concept layer as an ontology module.",
    )
    parser.add_argument(
        "--node-ids",
        default=None,
        help="Comma-separated engine node ids: distill that subgraph into a "
        "graph directory with an export manifest, instead of building from a source.",
    )
    return parser


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    if not (args.skill_name or args.graph_name):
        parser.error("give a skill name or --graph-name")
    generate_skill(
        args.source,
        args.skill_name,
        args.description,
        args.max_depth,
        args.target_type,
        args.max_file_kb,
        args.output_dir,
        args.max_pages,
        args.concepts,
        args.node_ids,
        args.graph_name,
    )


if __name__ == "__main__":
    main()
