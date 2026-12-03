"""US-SKILL-GRAPH-BUILDER-R003 and R004: provenance, ontology layer, current owners only."""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
from rdflib import OWL, RDF, RDFS, Graph, URIRef

from universal_skills.skill_graph_pipeline import SkillGraphPipeline, SourceSpec

ROOT = Path(__file__).resolve().parents[1]
BUILDER_DIR = ROOT / "universal_skills" / "skills" / "skill-graph-builder"
SCRIPT = BUILDER_DIR / "scripts" / "generate_skill.py"
PIPELINE_DIR = ROOT / "universal_skills" / "skill_graph_pipeline"
CORE = "https://knuckles-team.github.io/ontology/core"
SOURCE_KINDS = {"web", "pdf", "office", "dir", "url_reader", "rest", "database",
                "mcp_tool", "generated", "kg_query", "llms"}  # fmt: skip


def _load_builder():
    spec = importlib.util.spec_from_file_location("generate_skill_pipeline_test", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _docs(tmp_path: Path) -> Path:
    source = tmp_path / "docs"
    (source / "guide").mkdir(parents=True, exist_ok=True)
    (source / "guide" / "install.md").write_text("# Install\n\n## Steps\n\nRun it.\n")
    (source / "overview.md").write_text("# Overview\n\nWhat it is.\n")
    return source


def _gate(graph: Path) -> list[str]:
    """The managed-graph contract the skill-graphs gate enforces, applied to one graph."""
    errors: list[str] = []
    front = dict(
        line.split(": ", 1)
        for line in (graph / "SKILL.md").read_text().split("---")[1].strip().splitlines()
    )
    manifest = json.loads((graph / "sources.json").read_text())
    reference = sorted((graph / "reference").rglob("*.md"))
    checks = {
        "name differs from folder": front["name"] == graph.name,
        "description empty": bool(front["description"]),
        "skill_type is not graph": front["skill_type"] == "graph",
        "schema": manifest["schema"] == "skill-graph-sources/v1",
        "builder_version missing": bool(manifest["builder_version"]),
        "built_at missing": bool(manifest["built_at"]),
        "file_count mismatch": front["file_count"] == str(len(reference)),
        "nested reference file": all(len(p.relative_to(graph / "reference").parts) == 1 for p in reference),
        "unknown source kind": all(s["kind"] in SOURCE_KINDS for s in manifest["sources"]),
    }
    errors += [name for name, ok in checks.items() if not ok]
    for entry in manifest["files"]:
        data = (graph / entry["path"]).read_bytes()
        if "sha256:" + hashlib.sha256(data).hexdigest() != entry["sha256"]:
            errors.append(f"digest mismatch {entry['path']}")
    for section in json.loads((graph / "index.json").read_text())["sections"]:
        if not (graph / section["path"]).is_file():
            errors.append(f"index path {section['path']}")
    return errors


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R003.1")
def test_build_writes_manifest_and_graph_type(tmp_path: Path) -> None:
    """A directory source builds into a graph the contract gate accepts."""
    out = tmp_path / "out"
    builder = _load_builder()
    result = builder.generate_skill(str(_docs(tmp_path)), "demo", output_dir=str(out))
    graph = Path(result["skill_dir"])
    assert graph.name == "demo-docs"
    assert _gate(graph) == []
    manifest = json.loads((graph / "sources.json").read_text())
    (source,) = manifest["sources"]
    assert set(source) == {"kind", "uri", "options", "extractor", "fetched_at", "content_hash", "doc_count"}
    assert source["doc_count"] == 2
    assert all(set(f) == {"path", "sha256", "bytes"} for f in manifest["files"])
    assert re.fullmatch(r"reference/[0-9a-f]{8}\.md", manifest["files"][0]["path"])
    assert "skill_type: graph" in (graph / "SKILL.md").read_text()


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R003.2")
def test_build_writes_core_rooted_ontology_module(tmp_path: Path) -> None:
    """The concept layer is a Turtle module with core-rooted classes and no imports."""
    out = tmp_path / "skills"
    out.mkdir()
    result = SkillGraphPipeline().build(
        "demo-docs", [SourceSpec("dir", str(_docs(tmp_path)))], out, concepts=True
    )
    module = tmp_path / "ontology" / "demo-docs.ttl"
    graph = Graph().parse(module, format="turtle")
    iri = URIRef("https://knuckles-team.github.io/ontology/connector/skillgraph/demo-docs")
    assert (iri, RDF.type, OWL.Ontology) in graph
    assert not list(graph.objects(None, OWL.imports))
    classes = {str(c) for c in graph.subjects(RDF.type, OWL.Class)}
    assert len(classes) == 2
    for cls in classes:
        parents = [str(p) for p in graph.objects(URIRef(cls), RDFS.subClassOf)]
        assert parents
        assert all(p.startswith(CORE + "#") for p in parents)
    manifest = json.loads((Path(result["skill_dir"]) / "sources.json").read_text())
    assert manifest["kg_ontology"] == "demo-docs"
    assert set(manifest["concepts"]) == classes
    plain = SkillGraphPipeline().build("plain-docs", [SourceSpec("dir", str(_docs(tmp_path)))], out)
    plain_manifest = json.loads((Path(plain["skill_dir"]) / "sources.json").read_text())
    assert plain_manifest["kg_ontology"] is None
    assert plain_manifest["concepts"] == []


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R004.1")
def test_builder_imports_no_retired_package(tmp_path: Path) -> None:
    """No module of the builder or its pipeline imports meristem, and every verb works."""
    for script in [*BUILDER_DIR.rglob("*.py"), *PIPELINE_DIR.rglob("*.py")]:
        for node in ast.walk(ast.parse(script.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else []
            if isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            assert all(n.split(".")[0] != "meristem" for n in names), script.name
    source = _docs(tmp_path)
    pipe = SkillGraphPipeline()
    graph = Path(pipe.build("verbs-docs", [SourceSpec("dir", str(source))], tmp_path)["skill_dir"])
    assert pipe.status(graph)["state"] == "current"
    assert pipe.distill(graph).read_text().startswith("# verbs-docs overview")
    pipe.restyle(graph)
    assert _gate(graph) == []
    (source / "overview.md").write_text("# Overview\n\nChanged.\n")
    assert pipe.status(graph)["state"] == "stale"
    assert pipe.refresh(graph)["action"] == "rebuilt"
    assert json.loads((graph / "sources.json").read_text())["skill_graph_version"] == "1.0.1"
    assert pipe.refresh(graph) == {"action": "unchanged", "name": "verbs-docs"}
    assert pipe.rebuild(graph)["version"] == "1.0.2"


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R004.2")
def test_retired_flags_are_refused(tmp_path: Path) -> None:
    """--no-kg, --ingest-kg and --append are usage errors; no record keeps kg_ingested."""
    source = _docs(tmp_path)
    for flag in ("--no-kg", "--ingest-kg", "--append"):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(source), "demo", "--output-dir", str(tmp_path / "o"), flag],
            capture_output=True,
            text=True,
            check=False,
            timeout=60,
        )
        assert result.returncode == 2, flag
        assert "unrecognized arguments" in result.stderr
    assert not (tmp_path / "o").exists()
    help_text = subprocess.run(
        [sys.executable, str(SCRIPT), "--help"], capture_output=True, text=True, check=True, timeout=60
    ).stdout
    assert "kg" not in help_text.lower()
    built = SkillGraphPipeline().build("clean-docs", [SourceSpec("dir", str(source))], tmp_path)
    assert "kg_ingested" not in (Path(built["skill_dir"]) / "sources.json").read_text()
    assert "kg_enrich" not in (PIPELINE_DIR / "pipeline.py").read_text()


def test_pages_of_one_crawl_never_overwrite_each_other(tmp_path: Path) -> None:
    """Many pages from one start URL, some with one title, still make one file each."""
    from universal_skills.skill_graph_pipeline import AcquiredDoc

    pages = [AcquiredDoc(f"p{n}.md", "# Same\n\ntext", "https://docs.example.org/") for n in range(6)]
    pipe = SkillGraphPipeline(crawler_fn=lambda spec: pages)
    result = pipe.build("crawl-docs", [SourceSpec("web", "https://docs.example.org/")], tmp_path)
    assert result["file_count"] == 6
    assert len(list((Path(result["skill_dir"]) / "reference").iterdir())) == 6
    assert result["validation_errors"] == []
