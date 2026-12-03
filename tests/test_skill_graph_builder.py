"""US-SKILL-GRAPH-BUILDER-R001 and R002.1: naming, kinds, flattening, output, crawl."""

from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "universal_skills" / "skills" / "skill-graph-builder" / "scripts" / "generate_skill.py"
CRAWL = ROOT / "universal_skills" / "skills" / "web-crawler" / "scripts" / "crawl.py"


@pytest.fixture()
def builder():
    """The builder script loaded as a module."""
    spec = importlib.util.spec_from_file_location("generate_skill_under_test", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _RecordingPipeline:
    """Stands in for the pipeline to capture what the CLI hands it."""

    built: dict = {}

    def __init__(self, crawler_fn=None) -> None:
        self.crawler_fn = crawler_fn

    def build(self, name, specs, out_dir, **kwargs):
        type(self).built = {"name": name, "specs": specs, "out_dir": out_dir, **kwargs}
        (out_dir / name).mkdir(parents=True, exist_ok=True)
        return {"skill_dir": str(out_dir / name), "file_count": 0, "version": "1.0.0", "validation_errors": []}


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R001.1")
def test_graph_name_gets_docs_suffix_and_is_portable(builder, monkeypatch, tmp_path) -> None:
    """A name without -docs gets it; a very long name stays within 80 characters."""
    monkeypatch.setattr(builder, "SkillGraphPipeline", _RecordingPipeline)
    source = tmp_path / "src"
    source.mkdir()
    builder.generate_skill(str(source), "pandas", output_dir=str(tmp_path / "out"))
    assert _RecordingPipeline.built["name"] == "pandas-docs"
    builder.generate_skill(str(source), "already-docs", output_dir=str(tmp_path / "out"))
    assert _RecordingPipeline.built["name"] == "already-docs"
    builder.generate_skill(str(source), "x" * 300, output_dir=str(tmp_path / "out"))
    long_name = _RecordingPipeline.built["name"]
    assert len(long_name) <= 80
    assert hashlib.sha256((("x" * 300) + "-docs").encode()).hexdigest()[:32] in long_name


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R001.2")
def test_sources_are_classified_by_kind(builder, tmp_path) -> None:
    """http(s) is web, .pdf is pdf, other office extensions are office, the rest dir."""
    pdf = tmp_path / "manual.pdf"
    pdf.write_bytes(b"%PDF")
    sheet = tmp_path / "table.xlsx"
    sheet.write_bytes(b"x")
    notes = tmp_path / "notes"
    notes.mkdir()
    raw = f"https://docs.example.org/guide, {sheet}, https://files.example.org/a.pdf?v=1, {pdf}, {notes}"
    specs = builder._classify_sources(raw, 3)
    assert [s.kind for s in specs] == ["web", "office", "pdf", "pdf", "dir"]
    assert specs[0].options == {"max_depth": 3}
    assert builder._classify_sources("", 2) == []


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R001.3")
def test_flatten_hashes_names_and_repoints_the_manifests(builder, tmp_path) -> None:
    """Nested reference files become <hash>.md; index, sources and links follow."""
    graph = tmp_path / "demo-docs"
    (graph / "reference" / "guide").mkdir(parents=True)
    (graph / "reference" / "guide" / "intro.md").write_text("# Intro\n")
    (graph / "reference" / "guide" / "again.md").write_text("# Again\n")
    url = "https://docs.example.org/intro"
    sections = [
        {"path": "reference/guide/intro.md", "title": "Intro", "group": "guide", "url": url},
        {"path": "reference/guide/again.md", "title": "Again", "group": "guide", "url": url},
    ]
    (graph / "index.json").write_text(json.dumps({"sections": sections}))
    files = [{"path": s["path"], "sha256": "sha256:00", "bytes": 1} for s in sections]
    (graph / "sources.json").write_text(json.dumps({"files": files}))
    (graph / "SKILL.md").write_text("- [Intro](reference/guide/intro.md)\n- [Again](reference/guide/again.md)\n")
    builder._flatten_reference_tree(graph)
    digest = hashlib.sha256(url.encode()).hexdigest()
    assert sorted(p.name for p in (graph / "reference").iterdir()) == sorted([f"{digest[:8]}.md", f"{digest[:12]}.md"])
    index = json.loads((graph / "index.json").read_text())
    moved = [s["path"] for s in index["sections"]]
    assert moved == [f"reference/{digest[:8]}.md", f"reference/{digest[:12]}.md"]
    assert [f["path"] for f in json.loads((graph / "sources.json").read_text())["files"]] == moved
    skill = (graph / "SKILL.md").read_text()
    assert all(f"]({path})" in skill for path in moved)
    assert "guide/" not in skill


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R001.4")
def test_output_goes_to_the_graph_collection_or_the_cache(builder, monkeypatch, tmp_path) -> None:
    """--output-dir wins; else the sibling skill-graphs checkout; else the cache."""
    assert builder._resolve_out_dir("skill-graphs", str(tmp_path / "chosen")) == tmp_path / "chosen"
    monkeypatch.setattr(Path, "home", lambda: tmp_path / "home")
    pkg_root = tmp_path / "ws" / "pkgs" / "universal_skills"
    pkg_root.mkdir(parents=True)
    cache = builder._resolve_out_dir("skill-graphs", None, pkg_root)
    assert cache == tmp_path / "home" / ".cache" / "universal-skills" / "skill-graphs"
    assert cache.is_dir()
    collection = tmp_path / "ws" / "skill-graphs" / "skill_graphs" / "skills"
    collection.mkdir(parents=True)
    assert builder._resolve_out_dir("skill-graphs", None, pkg_root) == collection
    assert builder._resolve_out_dir("skills", None, pkg_root) == pkg_root


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R002.1")
def test_web_sources_are_fetched_by_the_web_crawler_skill(builder, monkeypatch) -> None:
    """One crawler run with the mapped flags; one AcquiredDoc per written file."""
    calls: list[list[str]] = []

    def fake_run(cmd, check):
        calls.append(cmd)
        out = Path(cmd[cmd.index("--output-dir") + 1])
        (out / "a1b2c3d4.md").write_text("# First\n")
        (out / "e5f6a7b8.md").write_text("# Second\n")

    monkeypatch.setattr(builder.subprocess, "run", fake_run)
    spec = builder.SourceSpec("web", "https://docs.example.org/", {"max_pages": 7})
    docs = builder._make_crawler_fn()(spec)
    (cmd,) = calls
    assert Path(cmd[1]) == CRAWL
    assert CRAWL.is_file()
    assert cmd[cmd.index("--urls") + 1] == "https://docs.example.org/"
    assert cmd[cmd.index("--max-pages") + 1] == "7"
    assert [d.rel_path for d in docs] == ["a1b2c3d4.md", "e5f6a7b8.md"]
    assert {d.source_uri for d in docs} == {"https://docs.example.org/"}


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R001.5")
def test_explicit_graph_name_is_used_without_the_docs_suffix(builder, monkeypatch, tmp_path) -> None:
    """--graph-name keeps the name exactly, so existing graph names stay stable."""
    monkeypatch.setattr(builder, "SkillGraphPipeline", _RecordingPipeline)
    source = tmp_path / "src"
    source.mkdir()
    builder.generate_skill(str(source), "", output_dir=str(tmp_path / "out"), graph_name="trading-strategies")
    assert _RecordingPipeline.built["name"] == "trading-strategies"
    builder.generate_skill(str(source), "pandas", output_dir=str(tmp_path / "out"))
    assert _RecordingPipeline.built["name"] == "pandas-docs"
    parsed = builder._parser().parse_args([str(source), "--graph-name", "trading-risk-management"])
    assert parsed.graph_name == "trading-risk-management" and parsed.skill_name == ""
