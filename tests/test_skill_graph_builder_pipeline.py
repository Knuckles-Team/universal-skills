"""US-SKILL-GRAPH-BUILDER-R003 to R005: provenance, ontology layer, current owners, engine export."""

from __future__ import annotations

import ast
import asyncio
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import pytest
from rdflib import OWL, RDF, RDFS, Graph, URIRef

from arbora_fixture import CLIENT_DOUBLE, TOKEN, FixtureArbora
from universal_skills.skill_graph_pipeline import SkillGraphPipeline, SourceSpec

ROOT = Path(__file__).resolve().parents[1]
BUILDER_DIR = ROOT / "universal_skills" / "skills" / "skill-graph-builder"
SCRIPT = BUILDER_DIR / "scripts" / "generate_skill.py"
PIPELINE_DIR = ROOT / "universal_skills" / "skill_graph_pipeline"
CORE = "https://knuckles-team.github.io/ontology/core"
SOURCE_KINDS = {"web", "pdf", "office", "dir", "url_reader", "rest", "database",
                "mcp_tool", "generated", "kg_query", "llms"}  # fmt: skip
#: The loopback engine's no-auth identity, and the connector the round trip
#: imports its distilled graph under.
TENANT = "local"
PRINCIPAL = "principal:sha256:" + hashlib.sha256(b"anonymous").hexdigest()
ENGINE_CONNECTOR = "skill-graph-roundtrip"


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
    exported = SkillGraphPipeline(
        subgraph_fn=lambda ids: {"nodes": [{"id": "n1", "properties": {}}], "edges": []}
    ).distill("export-docs", ["n1"], tmp_path / "exports")
    assert _gate(Path(exported["skill_dir"])) == []
    assert (Path(exported["skill_dir"]) / "export-manifest.json").is_file()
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


#: A research subgraph in the engine's own vocabulary: the statuses and
#: layers ride as the typed properties of the claim nodes, so the export
#: carries them without the builder inferring anything.
EXPORT_SUBGRAPH = {
    "nodes": [
        {
            "id": "claim-1",
            "properties": {
                "type": "ResearchClaim",
                "name": "Conservation holds at every scale",
                "source_url": "https://docs.example.org/claims/conservation",
                "status": "Established",
                "layer": "LayerEmpirical",
                "text": "# Conservation\n\nIt holds at every scale.\n",
            },
        },
        {
            "id": "claim-2",
            "properties": {
                "type": "ResearchClaim",
                "name": "The frontier question",
                "source_url": "https://docs.example.org/claims/frontier",
                "status": "ActiveFrontier",
                "layer": "LayerPattern",
                "text": "# Frontier\n\nStill open.\n",
            },
        },
        {"id": "note-1", "properties": {}},
    ],
    "edges": [
        {
            "source": "claim-1",
            "target": "claim-2",
            "properties": {"relationship": "overlapsTheme", "weight": 1},
        },
        {"source": "claim-2", "target": "note-1", "properties": {}},
    ],
}
EXPORT_NODE_IDS = ["claim-1", "claim-2", "note-1"]


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R005.1")
def test_export_manifest_carries_typed_properties_verbatim(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Every typed property survives the export byte-for-byte; an
    empty-properties entry keeps the R001.3 shape."""
    monkeypatch.syspath_prepend(str(CLIENT_DOUBLE))
    with FixtureArbora(
        {"eg.graph.GetSubgraph": lambda params: EXPORT_SUBGRAPH}
    ) as arbora:
        monkeypatch.setenv("ARBORA_URL", arbora.url)
        monkeypatch.setenv("ARBORA_TOKEN", TOKEN)
        result = SkillGraphPipeline().distill("research-docs", EXPORT_NODE_IDS, tmp_path)
    graph = Path(result["skill_dir"])
    assert result["validation_errors"] == []
    assert _gate(graph) == []
    assert arbora.ops == ["eg.graph.GetSubgraph"]
    assert arbora.calls[0][1] == {"node_ids": EXPORT_NODE_IDS}
    manifest = json.loads((graph / "export-manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema"] == "skill-graph-export/v1"
    claim = next(node for node in manifest["nodes"] if node["id"] == "claim-1")
    assert set(claim) == {"id", "type", "name", "source_url", "properties"}
    assert claim["type"] == "ResearchClaim"
    assert claim["name"] == "Conservation holds at every scale"
    assert claim["source_url"] == "https://docs.example.org/claims/conservation"
    assert claim["properties"] == EXPORT_SUBGRAPH["nodes"][0]["properties"]
    note = next(node for node in manifest["nodes"] if node["id"] == "note-1")
    assert note["properties"] == {}
    assert note["type"] == "" and note["name"] == "" and note["source_url"] == ""
    themed, bare = manifest["edges"]
    assert themed == {
        "source": "claim-1",
        "target": "claim-2",
        "rel_type": "overlapsTheme",
        "properties": {"relationship": "overlapsTheme", "weight": 1},
    }
    assert bare == {
        "source": "claim-2",
        "target": "note-1",
        "rel_type": "",
        "properties": {},
    }
    sources = json.loads((graph / "sources.json").read_text(encoding="utf-8"))
    (source,) = sources["sources"]
    assert source["kind"] == "kg_query"
    assert source["uri"] == "eg.graph.GetSubgraph"
    assert source["options"] == {"node_ids": EXPORT_NODE_IDS}
    bodies = "".join(
        p.read_text(encoding="utf-8") for p in sorted((graph / "reference").glob("*.md"))
    )
    assert "Conservation holds at every scale" in bodies
    bad = {"nodes": [{"id": "bad-1", "properties": {"payload": object()}}], "edges": []}
    with pytest.raises(ValueError, match="bad-1"):
        SkillGraphPipeline(subgraph_fn=lambda ids: bad).distill(
            "refused-docs", ["bad-1"], tmp_path / "refused"
        )
    assert not (tmp_path / "refused" / "refused-docs").exists()


def _engine_binary() -> str | None:
    try:
        from medulla.server_binary import resolve_server_binary

        return resolve_server_binary()
    except Exception:  # ImportError or ServerBinaryNotFoundError
        return None


async def _connect(process: subprocess.Popen[bytes], socket_path: Path) -> Any:
    from medulla.client import MedullaClient

    deadline = time.monotonic() + 30.0
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise AssertionError("the loopback engine exited while starting")
        if socket_path.exists():
            try:
                return await asyncio.wait_for(
                    MedullaClient.connect(socket_path=str(socket_path), auth_mode="none"),
                    timeout=5.0,
                )
            except (OSError, ConnectionError):
                pass
        await asyncio.sleep(0.2)
    raise AssertionError("the loopback engine did not serve its socket in time")


@pytest.fixture
async def engine(tmp_path: Path) -> Any:
    binary = _engine_binary()
    if binary is None:
        pytest.skip(
            "the medulla server binary is not installed; the served "
            "ConnectorPack.Import path needs a loopback engine"
        )
    # The engine refuses a socket path over the platform sun_path limit, which
    # a deep TMPDIR can push a pytest tmp_path past; the socket lives in a
    # short-lived short directory, the persistence under the pytest tmp_path.
    socket_dir = Path(tempfile.mkdtemp(prefix="egr"))
    socket_path = socket_dir / "s.sock"
    persist_dir = tmp_path / "persist"
    persist_dir.mkdir()
    process = subprocess.Popen(
        [
            binary,
            "--auth-mode",
            "none",
            "--socket-path",
            str(socket_path),
            "--persist-dir",
            str(persist_dir),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
        # The import binds the connector to the principal allowed to import it.
        env={**os.environ, "MEDULLA_CONNECTOR_PACK_IMPORTERS": f"{ENGINE_CONNECTOR}={PRINCIPAL}"},
    )
    client = None
    try:
        client = await _connect(process, socket_path)
        yield client
    finally:
        if client is not None:
            await client.close()
        process.send_signal(signal.SIGTERM)
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
        shutil.rmtree(socket_dir, ignore_errors=True)


@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R005")
@pytest.mark.spec("US-SKILL-GRAPH-BUILDER-R005.2")
@pytest.mark.timeout(120)
async def test_distill_then_pack_import_round_trips_properties(
    engine: Any, tmp_path: Path
) -> None:
    """A distilled graph re-ingested through the pack route carries every
    property; research statuses and layers survive as properties."""
    from medulla.connector_pack import (
        ConnectorPackArchiveBuilder,
        ConnectorPackClient,
        ConnectorPackEntryContent,
        PackProducer,
    )
    from medulla.generated.connector_pack import (
        AgentLibraryMutationContext,
        McpCatalogSnapshotBinding,
        PackAnnotations,
        PackEntryKind,
        PackImportResultImported,
        PackRef,
    )

    result = SkillGraphPipeline(subgraph_fn=lambda ids: EXPORT_SUBGRAPH).distill(
        "roundtrip-docs", EXPORT_NODE_IDS, tmp_path / "out"
    )
    graph = Path(result["skill_dir"])
    written = (graph / "export-manifest.json").read_bytes()
    manifest = json.loads(written)

    skill_uri = "skill://roundtrip-docs/SKILL.md"
    server = ConnectorPackEntryContent(
        kind=PackEntryKind.MCP_SERVER,
        uri=f"mcp-server://{ENGINE_CONNECTOR}",
        name=ENGINE_CONNECTOR,
        media_type="application/json",
        body=json.dumps({"name": ENGINE_CONNECTOR, "version": "0.0.1"}, sort_keys=True).encode(),
    )
    entries = [
        ConnectorPackEntryContent(
            kind=PackEntryKind.SKILL,
            uri=skill_uri,
            name="roundtrip-docs",
            media_type="text/markdown",
            body=(graph / "SKILL.md").read_bytes(),
            annotations=PackAnnotations(),
        )
    ]
    for path in sorted(p for p in graph.rglob("*") if p.is_file()):
        rel = path.relative_to(graph).as_posix()
        entries.append(
            ConnectorPackEntryContent(
                kind=PackEntryKind.SKILL_FILE,
                uri=f"skill-file://roundtrip-docs/{rel}",
                name=f"roundtrip-docs/{rel}",
                media_type="application/json" if rel.endswith(".json") else "text/markdown",
                body=path.read_bytes(),
                annotations=PackAnnotations(),
                references=(PackRef(kind=PackEntryKind.SKILL, uri=skill_uri),),
            )
        )
    archive = ConnectorPackArchiveBuilder.build(server, entries)

    zero = "0" * 64
    imported = await ConnectorPackClient(engine).import_pack(
        archive,
        connector=ENGINE_CONNECTOR,
        server_package_version="0.0.1",
        producer=PackProducer(name="skill-graph-builder", version="1.0.0"),
        catalog=McpCatalogSnapshotBinding(
            authorization_scope_digest=zero,
            catalog_generation=1,
            child_connection_generation=1,
            configuration_revision=1,
            snapshot_digest=zero,
        ),
        context=AgentLibraryMutationContext(
            actor_scope=f"{ENGINE_CONNECTOR}:content-import",
            attempt_nonce=zero,
            caller_principal=PRINCIPAL,
            created_at_ms=0,
            idempotency_key=f"{ENGINE_CONNECTOR}:content-import",
            policy_decision_id=f"{ENGINE_CONNECTOR}:policy-decision",
            policy_digest=zero,
            policy_revision=f"{ENGINE_CONNECTOR}:v1",
            principal=PRINCIPAL,
            purpose_id=f"{ENGINE_CONNECTOR}:content-import",
            request_id=1,
            tenant_id=TENANT,
        ),
    )
    assert isinstance(imported, PackImportResultImported), imported
    assert imported.receipt.connector == ENGINE_CONNECTOR

    back = await ConnectorPackClient(engine).content(
        tenant_id=TENANT,
        component_id=(
            f"mcp:{ENGINE_CONNECTOR}/skill_file/roundtrip-docs%2Fexport-manifest.json"
        ),
    )
    assert back.body == written
    served = json.loads(back.body)
    served_nodes = {node["id"]: node for node in served["nodes"]}
    served_edges = {(e["source"], e["target"]): e for e in served["edges"]}
    for node in manifest["nodes"]:
        assert served_nodes[node["id"]]["properties"] == node["properties"]
    for edge in manifest["edges"]:
        assert served_edges[(edge["source"], edge["target"])]["properties"] == edge["properties"]
    claim = served_nodes["claim-1"]
    assert claim["properties"]["status"] == "Established"
    assert claim["properties"]["layer"] == "LayerEmpirical"
    assert served_nodes["note-1"]["properties"] == {}
