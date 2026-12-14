"""The one-shot brief generation (US-CONNECTOR-BUILDER-R020) and the short skill (R021).

The tests are offline: the catalog comes from `tests/connector_builder_catalog.json`
(the lane interpreter's scion-sdk predates the shipped catalog), the workspace
manifest comes from `tests/connector_builder_workspace.yml`, the name lookups
are driven through a faked probe, and the generated client tests are asserted as
text and parsed — their runtime proof is the generated suite under the pinned
SDK (`test_a_brief_generated_repository_passes_its_own_gates_with_zero_hand_edits`).
"""

from __future__ import annotations

import ast
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
import yaml

SKILL = Path(__file__).resolve().parents[1] / "universal_skills/skills/connector-builder"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import scaffold_brief
from scaffold_catalog import CORE_NAMESPACE, CatalogError, check_ontologies
from scaffold_catalog import load as load_catalog
from scaffold_overlap import OverlapError

import connector_builder_support

CATALOG = Path(__file__).resolve().parent / "connector_builder_catalog.json"
WORKSPACE = Path(__file__).resolve().parent / "connector_builder_workspace.yml"
RUFF = "ruff@0.16.0"


@pytest.fixture(autouse=True)
def _free_name_lookups(monkeypatch):
    """The two name lookups never reach the network in these offline tests."""
    monkeypatch.setattr(scaffold_brief, "_probe", lambda url: "free")


def _rest_brief() -> dict[str, object]:
    """A valid two-upstream REST brief: one GET-heavy upstream and one with a destructive op."""
    return {
        "name": "noaa-hazards",
        "summary": "NOAA buoy stations and NCEI hazard events over MCP.",
        "kind": "rest",
        "upstreams": [
            {
                "prefix": "ndbc",
                "auth": "none",
                "record": {"class": "BuoyStation", "parent": "Observation"},
                "operations": [
                    {
                        "name": "get_station",
                        "method": "GET",
                        "path": "/stations/{station_id}",
                        "summary": "Read one buoy station",
                        "query": ["limited:boolean"],
                    },
                    {"name": "list_stations", "method": "GET", "path": "/stations", "summary": "List the buoy stations", "query": ["state:string"]},
                ],
            },
            {
                "prefix": "ncei",
                "auth": "bearer",
                "record": {"class": "HazardEvent", "parent": "Event"},
                "operations": [
                    {"name": "get_event", "method": "GET", "path": "/events/{event_id}", "summary": "Read one hazard event"},
                    {"name": "delete_event", "method": "DELETE", "path": "/events/{event_id}", "summary": "Delete one hazard event"},
                ],
            },
        ],
        "joins": [
            {
                "question": "Which buoy stations lie near a hazard event?",
                "connectors": ["wave-forecast-connector", "tide-gauge-connector"],
                "keys": "the station identifier and the event identifier",
                "owl": "stationNear joins BuoyStation onto core:Place",
                "shacl": "every HazardEvent names at least one nearby BuoyStation",
                "uql": "MATCH (s:BuoyStation)-[:stationNear]->(e:HazardEvent) RETURN s.id, e.id",
                "properties": [{"name": "stationNear", "domain": "BuoyStation", "range": "Place"}],
            },
            {
                "question": "Which hazard events were observed by which stations?",
                "connectors": ["wave-forecast-connector", "tsunami-warning-connector"],
                "keys": "the event identifier and the station identifier",
                "owl": "eventObserved joins HazardEvent onto core:Observation",
                "shacl": "every BuoyStation observes at most the events of its region",
                "uql": "MATCH (e:HazardEvent)-[:eventObserved]->(s:BuoyStation) RETURN e.id, s.id",
                "properties": [{"name": "eventObserved", "domain": "HazardEvent", "range": "Observation"}],
            },
            {
                "question": "Which datasets document a station's observations?",
                "connectors": ["tide-gauge-connector", "wave-forecast-connector"],
                "keys": "the dataset identifier and the station identifier",
                "owl": "documentedBy joins BuoyStation onto core:Document",
                "shacl": "every document names the station it documents",
                "uql": "MATCH (d:Document)-[:documentedBy]->(s:BuoyStation) RETURN d.id",
                "properties": [{"name": "documentedBy", "domain": "BuoyStation", "range": "Document"}],
            },
        ],
    }


def _cli_brief() -> dict[str, object]:
    """A valid CLI brief: one bounded run vector and one read vector, three fleet joins."""
    return {
        "name": "ngspice-batch",
        "summary": "Ngspice batch simulation vectors over MCP.",
        "kind": "cli",
        "cli": {
            "command": "ngspice",
            "timeout": 30,
            "vectors": [
                {
                    "name": "run_batch",
                    "summary": "Run one batch simulation from a circuit file",
                    "arguments": ["circuit", "output"],
                    "inputs": {"circuit.sp": "circuit"},
                    "args": ["-c", "{circuit}", "-o", "{output}"],
                    "artifacts": ["*.raw"],
                    "record": {"class": "SimulationRun", "parent": "Artifact"},
                },
                {
                    "name": "list_models",
                    "summary": "List the available model cards",
                    "arguments": [],
                    "args": ["--help"],
                    "record": {"class": "ModelCard", "parent": "Document"},
                },
            ],
        },
        "joins": [
            {
                "question": "Which simulation runs produced which artifacts?",
                "connectors": ["wave-forecast-connector", "tide-gauge-connector"],
                "keys": "the run identifier and the artifact file name",
                "owl": "producedArtifact joins SimulationRun onto core:Artifact",
                "shacl": "every simulation run names the artifacts it produced",
                "uql": "MATCH (r:SimulationRun)-[:producedArtifact]->(a:Artifact) RETURN r.id, a.name",
                "properties": [{"name": "producedArtifact", "domain": "SimulationRun", "range": "Artifact"}],
            },
            {
                "question": "Which model cards document which simulation runs?",
                "connectors": ["tsunami-warning-connector", "wave-forecast-connector"],
                "keys": "the model card identifier and the run identifier",
                "owl": "documentedByRun joins ModelCard onto core:Document",
                "shacl": "every model card documents the runs that used it",
                "uql": "MATCH (m:ModelCard)-[:documentedByRun]->(r:SimulationRun) RETURN m.id, r.id",
                "properties": [{"name": "documentedByRun", "domain": "ModelCard", "range": "Document"}],
            },
            {
                "question": "Which regions ran which simulations?",
                "connectors": ["tide-gauge-connector", "tsunami-warning-connector"],
                "keys": "the region identifier and the run identifier",
                "owl": "runInRegion joins SimulationRun onto core:Region",
                "shacl": "every simulation run names the region it ran in",
                "uql": "MATCH (r:SimulationRun)-[:runInRegion]->(g:Region) RETURN r.id, g.name",
                "properties": [{"name": "runInRegion", "domain": "SimulationRun", "range": "Region"}],
            },
        ],
    }


def _write(tmp_path: Path, name: str, brief: dict[str, object]) -> Path:
    path = tmp_path / name
    path.write_text(yaml.safe_dump(brief, sort_keys=False), encoding="utf-8")
    return path


def _rest_tree(tmp_path: Path) -> dict[str, str]:
    return scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "rest.yml", _rest_brief())), CATALOG, WORKSPACE)


def _cli_tree(tmp_path: Path) -> dict[str, str]:
    return scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "cli.yml", _cli_brief())), CATALOG, WORKSPACE)


# spec: US-CONNECTOR-BUILDER-R020.1
def test_a_brief_is_validated_against_the_schema_and_refuses_with_codes(tmp_path):
    valid = _write(tmp_path, "brief.yml", _rest_brief())
    assert scaffold_brief.load(valid)["name"] == "noaa-hazards"
    mutations = (
        ("unknown-top-level", lambda b: b.update({"version": "1"})),
        ("missing-joins", lambda b: b.pop("joins")),
        ("two-joins", lambda b: b.update({"joins": b["joins"][:2]})),
        ("bad-operation-name", lambda b: b["upstreams"][0]["operations"][0].update({"name": "Get Station"})),
        ("rest-without-upstreams", lambda b: b.pop("upstreams")),
    )
    for label, mutate in mutations:
        brief = _rest_brief()
        mutate(brief)
        path = _write(tmp_path, f"{label}.yml", brief)
        with pytest.raises(scaffold_brief.BriefError) as error:
            scaffold_brief.load(path)
        assert error.value.code == "BRIEF_INVALID", label
    brief = _rest_brief()
    brief["upstreams"][0].pop("prefix")
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.load(_write(tmp_path, "nested.yml", brief))
    assert error.value.code == "BRIEF_INVALID"
    assert "/upstreams/0" in str(error.value)
    broken = tmp_path / "broken.yml"
    broken.write_text("name: [unclosed\n", encoding="utf-8")
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.load(broken)
    assert error.value.code == "BRIEF_UNREADABLE"
    # A non-scalar query argument refuses at the model, naming the argument.
    brief = _rest_brief()
    brief["upstreams"][0]["operations"][0]["query"] = ["tags:array"]
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "query.yml", brief)), CATALOG, WORKSPACE)
    assert error.value.code == "BRIEF_INVALID"
    assert "query" in str(error.value)
    # A refused brief writes nothing.
    out = tmp_path / "out"
    with pytest.raises(scaffold_brief.BriefError):
        scaffold_brief.scaffold(broken, out, catalog=CATALOG, workspace=WORKSPACE)
    assert not out.exists()


# spec: US-CONNECTOR-BUILDER-R020.2
def test_the_fleet_name_follows_the_creative_connector_rule(tmp_path):
    fleet, written = scaffold_brief.scaffold(_write(tmp_path, "brief.yml", _rest_brief()), tmp_path / "out", catalog=CATALOG, workspace=WORKSPACE)
    assert fleet == "noaa-hazards-connector"
    assert written
    assert (tmp_path / "out" / fleet / "noaa_hazards_connector/__init__.py").is_file()
    brief = _rest_brief()
    brief["name"] = "noaa-hazards-connector"
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.scaffold(_write(tmp_path, "double.yml", brief), tmp_path / "out2", catalog=CATALOG, workspace=WORKSPACE)
    assert error.value.code == "NAME_FORMAT"
    assert not (tmp_path / "out2").exists()
    brief = _rest_brief()
    brief["name"] = "Noaa_Hazards"
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.load(_write(tmp_path, "kebab.yml", brief))
    assert error.value.code == "BRIEF_INVALID"


# spec: US-CONNECTOR-BUILDER-R020.2
def test_check_name_refuses_when_the_lookup_cannot_complete(monkeypatch):
    # A malformed name never reaches the network.
    assert scaffold_brief.check_name("demo") == 2
    seen: list[str] = []
    monkeypatch.setattr(scaffold_brief, "_probe", lambda url: seen.append(url) or "free")
    assert scaffold_brief.check_name("noaa-hazards-connector") == 0
    assert seen == [
        scaffold_brief.PYPI_URL.format(fleet="noaa-hazards-connector"),
        scaffold_brief.ORG_URL.format(fleet="noaa-hazards-connector"),
    ]
    for outcome, code in (("taken", 1), ("offline", 2)):
        monkeypatch.setattr(scaffold_brief, "_probe", lambda url, outcome=outcome: outcome)
        assert scaffold_brief.check_name("noaa-hazards-connector") == code


# spec: US-CONNECTOR-BUILDER-R020.3
def test_a_rest_brief_generates_one_sdk_client_per_upstream(tmp_path):
    files = _rest_tree(tmp_path)
    client = files["noaa_hazards_connector/api_client.py"]
    assert "class NdbcApi:" in client
    assert "class NceiApi:" in client
    auth = files["noaa_hazards_connector/auth.py"]
    assert auth.count("client_factory(") == 2
    assert "NoAuth()" in auth
    assert 'Bearer(env="NOAA_HAZARDS_NCEI_TOKEN")' in auth
    assert 'url_env="NOAA_HAZARDS_NDBC_BASE_URL"' in auth
    init = files["noaa_hazards_connector/__init__.py"]
    assert "verbose_targets" not in init
    assert 'tool_prefix="ndbc"' in init
    assert 'prefix="ncei"' in init
    assert "register_condensed_surface" in init
    # Each registration carries its client's declaration manifest (R020.3),
    # and one registration is one tuple.
    assert "manifest=MANIFEST_NDBC" in init and "manifest=MANIFEST_NCEI" in init
    assert "extra_registrations=(_register_ncei_surface,)," in init
    # Every route constant holds its assignment on one line (R015.3): the
    # constant's name stays on the line carrying the path.
    assert not any(line.startswith("endpoint_") and line.rstrip().endswith("(") for line in init.splitlines())
    operator = json.loads(files["noaa_hazards_connector/prompts/noaa-hazards-operator.json"])
    assert "ncei_events" in operator["agent"]["guardrails"]["approval_required"]
    assert "ndbc_stations" not in operator["agent"]["guardrails"]["approval_required"]
    project = tomllib.loads(files["pyproject.toml"])["project"]
    assert project["dependencies"] == ["scion-sdk[mcp]>=0.16.0,<0.17", "httpx>=0.29.0", "rdflib>=7.6.0"]
    for rel, text in files.items():
        if rel.endswith(".py"):
            ast.parse(text)


# spec: US-CONNECTOR-BUILDER-R020.3
def test_the_generated_rest_tests_run_over_mock_transport_with_real_assertions(tmp_path):
    files = _rest_tree(tmp_path)
    tests = files["tests/test_api_client.py"]
    assert "httpx.MockTransport" in tests
    assert "request.method == verb.upper()" in tests
    assert "request.url.path == path" in tests
    assert "dict(request.url.params) == query" in tests
    assert "json.loads(request.content) == body" in tests
    assert 'error.value.reason == "NOT_FOUND"' in tests
    assert "assert calls == []" in tests
    # One data row per operation, and the empty-id rows of the guarded operations.
    assert tests.count('"/stations/1"') + tests.count('"/stations"') + tests.count('"/events/1"') >= 3
    ast.parse(tests)


# spec: US-CONNECTOR-BUILDER-R020.4
def test_a_cli_brief_generates_bounded_sandboxed_vectors_with_artifacts(tmp_path):
    files = _cli_tree(tmp_path)
    client = files["ngspice_batch_connector/api_client.py"]
    assert "class Api:" in client
    assert "def run_batch(self, circuit: str, output: str)" in client
    assert "def list_models(self)" in client
    assert "tempfile.TemporaryDirectory" in client
    assert "timeout=bound" in client
    assert "check=False" in client
    assert 'setting("NGSPICE_BATCH_COMMAND", "ngspice")' in client
    assert 'setting("NGSPICE_BATCH_TIMEOUT", 30)' in client
    assert 'RefusalError("CLI_NOT_FOUND"' in client
    assert re.search(r'RefusalError\(\s*"TIMEOUT"', client)
    assert "root.glob(pattern)" in client
    # The vector is built from the arguments; the command is never repeated.
    assert '["-c", circuit, "-o", output]' in client
    project = tomllib.loads(files["pyproject.toml"])["project"]
    assert project["dependencies"] == ["scion-sdk[mcp]>=0.16.0,<0.17", "rdflib>=7.6.0"]
    for rel, text in files.items():
        if rel.endswith(".py"):
            ast.parse(text)


# spec: US-CONNECTOR-BUILDER-R020.4
def test_the_cli_tests_drive_a_fake_executable(tmp_path):
    files = _cli_tree(tmp_path)
    tests = files["tests/test_api_client.py"]
    assert "def _fake(tmp_path: Path, body: str, name: str) -> str:" in tests
    assert "script.chmod(0o755)" in tests
    assert 'assert record.read_text().splitlines() == ["-c", "x", "-o", "x"]' in tests
    assert 'error.value.reason == "TIMEOUT"' in tests
    assert "assert sandbox != Path.cwd()" in tests
    assert "assert not sandbox.exists()" in tests
    assert 'result["artifacts"] == {"circuit.sp.raw": "raw"}' in tests
    ast.parse(tests)


# spec: US-CONNECTOR-BUILDER-R020.10
def test_an_api_key_upstream_declares_the_key_and_refuses_when_absent(tmp_path, monkeypatch):
    monkeypatch.delenv("NOAA_HAZARDS_NCEI_API_KEY", raising=False)
    # The api-key upstream: the key setting plus exactly one key slot.
    keyed = {
        "prefix": "ncei",
        "auth": "api-key",
        "token_env": "NOAA_HAZARDS_NCEI_API_KEY",
        "key_header": "X-Api-Key",
        "record": {"class": "HazardEvent", "parent": "Event"},
        "operations": [
            {"name": "get_event", "method": "GET", "path": "/events/{event_id}", "summary": "Read one hazard event"},
            {"name": "delete_event", "method": "DELETE", "path": "/events/{event_id}", "summary": "Delete one hazard event"},
        ],
    }
    brief = _rest_brief()
    brief["upstreams"][1] = keyed
    # The declaration refuses with neither key slot or with both.
    for index, mutation in enumerate(({"drop": "key_header"}, {"key_query": "api_key"})):
        broken = _rest_brief()
        upstream = {**keyed}
        if "drop" in mutation:
            del upstream[mutation["drop"]]
        else:
            upstream.update(mutation)
        broken["upstreams"][1] = upstream
        with pytest.raises(scaffold_brief.BriefError) as error:
            scaffold_brief.scaffold(_write(tmp_path, f"keyed-{index}.yml", broken), tmp_path / f"out{index}", catalog=CATALOG, workspace=WORKSPACE)
        assert error.value.code == "BRIEF_INVALID", mutation
    # The generated auth module declares the key and the getter refuses without it.
    repo = tmp_path / "out"
    fleet, _ = scaffold_brief.scaffold(_write(tmp_path, "keyed.yml", brief), repo, catalog=CATALOG, workspace=WORKSPACE)
    auth = (repo / fleet / "noaa_hazards_connector" / "auth.py").read_text(encoding="utf-8")
    assert 'ApiKey(env="NOAA_HAZARDS_NCEI_API_KEY", header="X-Api-Key")' in auth
    from scion_sdk.exceptions import RefusalError

    sys.path.insert(0, str(repo / fleet))
    try:
        module = importlib.import_module("noaa_hazards_connector.auth")
        with pytest.raises(RefusalError) as error:
            module.get_ncei_client()
        assert error.value.reason == "API_KEY_MISSING"
    finally:
        sys.path.remove(str(repo / fleet))
        for name in [n for n in list(sys.modules) if n.startswith("noaa_hazards_connector")]:
            del sys.modules[name]


# spec: US-CONNECTOR-BUILDER-R020.11
def test_a_brief_with_several_clis_generates_one_method_per_vector_across_them(tmp_path):
    brief = _cli_brief()
    brief["cli"] = [
        brief["cli"],
        {
            "command": "esptool",
            "timeout": 20,
            "vectors": [
                {
                    "name": "erase_region",
                    "summary": "Erase one flash region",
                    "arguments": ["region"],
                    "args": ["erase_region", "{region}"],
                    "destructive": True,
                    "record": {"class": "SimulationRun", "parent": "Artifact"},
                },
            ],
        },
    ]
    files = scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "several.yml", brief)), CATALOG, WORKSPACE)
    client = files["ngspice_batch_connector/api_client.py"]
    # One method per vector across every CLI, each running its own command and bound.
    assert "def run_batch(self, circuit: str, output: str)" in client
    assert "def list_models(self)" in client
    assert "def erase_region(self, region: str)" in client
    assert 'setting("NGSPICE_BATCH_NGSPICE_COMMAND", "ngspice")' in client
    assert 'setting("NGSPICE_BATCH_ESPTOOL_COMMAND", "esptool")' in client
    assert 'setting("NGSPICE_BATCH_NGSPICE_TIMEOUT", 30)' in client
    assert 'setting("NGSPICE_BATCH_ESPTOOL_TIMEOUT", 20)' in client
    # One served tool per vector in the tools registrar.
    tools = files["ngspice_batch_connector/tools.py"]
    assert "async def ngspice_batch_run_batch(" in tools
    assert "async def ngspice_batch_list_models(" in tools
    assert "async def ngspice_batch_erase_region(" in tools
    assert '@destructive_actions("erase_region")' in tools
    for rel, text in files.items():
        if rel.endswith(".py"):
            ast.parse(text)


# spec: US-CONNECTOR-BUILDER-R020.12
def test_a_destructive_vector_is_declared_through_the_sdk_mechanism(tmp_path):
    brief = _cli_brief()
    brief["cli"]["vectors"][0]["destructive"] = True
    files = scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "destructive.yml", brief)), CATALOG, WORKSPACE)
    tools = files["ngspice_batch_connector/tools.py"]
    # The declaration is the SDK's mechanism: the stamp, the guard and the
    # confirmation — the tool carries no action parameter.
    assert "from scion_sdk.mcp.destructive import destructive_actions, guard_destructive" in tools
    assert '@destructive_actions("run_batch")' in tools
    assert "confirm: bool = False" in tools
    assert "ctx: Context | None = None" in tools
    assert 'refused = await guard_destructive(ctx, "run_batch"' in tools
    # The tool carries the confirmation arguments and no action parameter.
    assert "circuit: str, output: str, ctx: Context | None = None, confirm: bool = False" in tools
    # The generated test drives the confirmation refusal through the served tool.
    tests = files["tests/test_api_client.py"]
    assert "async def test_a_destructive_vector_is_confirmed_before_the_run(" in tests
    assert 'assert refused.data["cancelled"] is True' in tests
    for rel, text in files.items():
        if rel.endswith(".py"):
            ast.parse(text)


# spec: US-CONNECTOR-BUILDER-R020.12
def test_a_destructive_named_vector_without_the_declaration_refuses(tmp_path):
    brief = _cli_brief()
    brief["cli"]["vectors"][0]["name"] = "delete_batch"
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.scaffold(_write(tmp_path, "named.yml", brief), tmp_path / "out", catalog=CATALOG, workspace=WORKSPACE)
    assert error.value.code == "BRIEF_INVALID"
    assert "destructive: true" in str(error.value)
    assert not (tmp_path / "out").exists()


# spec: US-CONNECTOR-BUILDER-R020.5
def test_an_undeclared_parent_refuses(tmp_path):
    parents = (
        "Dragon",
        "Dataset",
        "https://knuckles-team.github.io/ontology/core#Nonexistent",
        "https://example.org/decoy#Dataset",
    )
    for index, parent in enumerate(parents):
        brief = _rest_brief()
        brief["upstreams"][0]["record"]["parent"] = parent
        path = _write(tmp_path, f"parent-{index}.yml", brief)
        with pytest.raises(scaffold_brief.BriefError) as error:
            scaffold_brief.scaffold(path, tmp_path / "out", catalog=CATALOG, workspace=WORKSPACE)
        assert error.value.code == "PARENT_UNDECLARED", parent
    assert not (tmp_path / "out").exists()


# spec: US-CONNECTOR-BUILDER-R020.5
def test_the_ontology_parents_come_only_from_the_declared_catalog(tmp_path):
    rdflib = pytest.importorskip("rdflib")
    from rdflib.namespace import OWL, RDF, RDFS

    files = _rest_tree(tmp_path)
    catalog = load_catalog(CATALOG)
    graph = rdflib.Graph()
    graph.parse(data=files["noaa_hazards_connector/ontology/noaa-hazards.ttl"], format="turtle")
    parents = {str(parent) for parent in graph.objects(None, RDFS.subClassOf)}
    assert parents
    for parent in parents:
        assert parent in catalog.classes, parent
    assert CORE_NAMESPACE + "Concept" in parents
    assert not list(graph.triples((None, OWL.imports, None)))
    classes = list(graph.subjects(RDF.type, OWL.Class))
    assert classes
    for cls in classes:
        # The dual-parent pattern: the specific parent plus core:Concept, both declared.
        assert len({str(parent) for parent in graph.objects(cls, RDFS.subClassOf)}) == 2
    # The scaffold source carries no hand-written parent list.
    source = (SCRIPTS / "scaffold_brief.py").read_text(encoding="utf-8")
    for local in ("Observation", "Event", "Place", "Document", "Artifact"):
        assert f"core#{local}" not in source
        assert f"ontology/core#{local}" not in source


# spec: US-CONNECTOR-BUILDER-R011.8
def test_a_generated_ontology_that_would_orphan_refuses(tmp_path):
    pytest.importorskip("rdflib")
    catalog = load_catalog(CATALOG)
    orphan = {
        "pkg/ontology/x.ttl": "@prefix : <http://example.org/x#> .\n"
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n\n"
        ":Orphan a owl:Class .\n",
    }
    with pytest.raises(CatalogError) as error:
        check_ontologies(orphan, catalog)
    assert error.value.code == "ORPHAN_CLASS"
    broken = {"pkg/ontology/x.ttl": ": : : not turtle (("}
    with pytest.raises(CatalogError) as error:
        check_ontologies(broken, catalog)
    assert error.value.code == "ONTOLOGY_PARSE"
    # A class that reaches a declared class through another declared class is not an orphan.
    linked = {
        "pkg/ontology/x.ttl": "@prefix : <http://example.org/x#> .\n"
        "@prefix core: <https://knuckles-team.github.io/ontology/core#> .\n"
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n\n"
        ":Leaf a owl:Class ; rdfs:subClassOf :Mid .\n"
        ":Mid a owl:Class ; rdfs:subClassOf core:Concept .\n",
    }
    check_ontologies(linked, catalog)


# spec: US-CONNECTOR-BUILDER-R020.6
def test_the_generated_spec_carries_the_cross_connector_section(tmp_path):
    files = _rest_tree(tmp_path)
    spec = files["specs/noaa-hazards-connector/spec.md"]
    assert "## Cross-connector use cases" in spec
    section = spec.split("## Cross-connector use cases", 1)[1]
    marks = list(re.finditer(r"^### CQ-(\d+)\b.*$", section, re.M))
    assert len(marks) >= 3
    for number, mark in enumerate(marks):
        block = section[mark.end() : marks[number + 1].start() if number + 1 < len(marks) else len(section)]
        for label in ("Join keys:", "OWL:", "SHACL:", "UQL:"):
            assert re.search(rf"^- {re.escape(label)} \S", block, re.M), label
    # The brief names at least two distinct other fleet connectors.
    others = {connector for join in _rest_brief()["joins"] for connector in join["connectors"]}
    others.discard("noaa-hazards-connector")
    assert len(others) >= 2
    # A brief with one distinct other connector refuses.
    brief = _rest_brief()
    for join in brief["joins"]:
        join["connectors"] = ["tide-gauge-connector"]
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "one.yml", brief)), CATALOG, WORKSPACE)
    assert error.value.code == "BRIEF_INVALID"
    # A record class with no join property refuses.
    brief = _rest_brief()
    brief["joins"][1]["properties"] = []
    with pytest.raises(scaffold_brief.BriefError) as error:
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "unjoined.yml", brief)), CATALOG, WORKSPACE)
    assert error.value.code == "BRIEF_INVALID"
    assert "HazardEvent" in str(error.value)


# spec: US-CONNECTOR-BUILDER-R020.6
def test_the_join_properties_exist_with_core_ranges(tmp_path):
    pytest.importorskip("rdflib")
    files = _rest_tree(tmp_path)
    tests = files["tests/test_ontology.py"]
    assert "def test_the_join_properties_exist_with_core_ranges" in tests
    assert "OWL.ObjectProperty" in tests
    assert "ranges.get(prop) == CORE + core" in tests
    for name in ("stationNear", "eventObserved", "documentedBy"):
        assert f'("{name}", ' in tests
    ast.parse(tests)
    # The generated test runs as generated: it reads the tree's own ontology.
    fleet, _ = scaffold_brief.scaffold(_write(tmp_path, "brief.yml", _rest_brief()), tmp_path / "out", catalog=CATALOG, workspace=WORKSPACE)
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_ontology.py", "-q", "-p", "no:cacheprovider"],
        cwd=tmp_path / "out" / fleet,
        env={**os.environ, "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr


# spec: US-CONNECTOR-BUILDER-R020.7
def test_contracts_are_aggregated_from_the_start_and_within_the_kiss_cap(tmp_path, monkeypatch):
    files = _rest_tree(tmp_path)
    contracts = files["noaa_hazards_connector/connector_contracts.py"]
    assert "ToolUseContract(" in contracts
    assert "SurfaceLink(" in contracts
    assert "DataLocation(" in contracts
    assert "BusinessRole(" in contracts
    # The contracts name the served condensed tools: one per resource.
    for tool in ("ndbc_stations", "ncei_events"):
        assert f'"{tool}"' in contracts
    ast.parse(contracts)
    assert len(contracts.splitlines()) <= scaffold_brief.CONTRACTS_CAP
    cli_contracts = _cli_tree(tmp_path)["ngspice_batch_connector/connector_contracts.py"]
    assert '"ngspice_batch_run_batch"' in cli_contracts
    assert len(cli_contracts.splitlines()) <= scaffold_brief.CONTRACTS_CAP
    # The cap guard refuses before the tree is written.
    monkeypatch.setattr(scaffold_brief, "CONTRACTS_CAP", 5)
    with pytest.raises(scaffold_brief.BriefError) as error:
        _rest_tree(tmp_path)
    assert error.value.code == "BRIEF_CONTRACTS_OVER_CAP"


# spec: US-CONNECTOR-BUILDER-R020.8
def test_every_generated_file_is_hook_clean(tmp_path):
    uvx = shutil.which("uvx")
    for kind, brief in (("rest", _rest_brief), ("cli", _cli_brief)):
        fleet, written = scaffold_brief.scaffold(_write(tmp_path, f"{kind}.yml", brief()), tmp_path / kind, catalog=CATALOG, workspace=WORKSPACE)
        repo = tmp_path / kind / fleet
        files = {path.relative_to(repo): path for path in repo.rglob("*") if path.is_file()}
        assert files
        for rel, path in files.items():
            text = path.read_text(encoding="utf-8")
            assert text.endswith("\n") and not text.endswith("\n\n"), rel
            assert "# noqa" not in text, rel
            for number, line in enumerate(text.splitlines(), 1):
                assert line == line.rstrip(), f"{rel}:{number}"
            name = str(rel)
            if name.endswith(".py"):
                ast.parse(text)
            elif name.endswith(".json"):
                json.loads(text)
            elif name.endswith(".toml"):
                tomllib.loads(text)
            elif name.endswith((".yml", ".yaml")):
                yaml.safe_load(text)
        if uvx is None:
            pytest.skip("uvx is not installed")
        for arguments in (("format", "--diff"), ("check",)):
            run = subprocess.run(
                [uvx, RUFF, *arguments, "."],
                cwd=repo,
                capture_output=True,
                text=True,
                timeout=600,
            )
            assert run.returncode == 0, f"{kind}: ruff {arguments[0]}: {run.stdout + run.stderr}"


# spec: US-CONNECTOR-BUILDER-R020.8
def test_a_brief_generated_repository_passes_its_own_gates_with_zero_hand_edits(tmp_path):
    pytest.importorskip("pipelines_hooks")
    fleet, written = scaffold_brief.scaffold(_write(tmp_path, "brief.yml", _rest_brief()), tmp_path / "out", catalog=CATALOG, workspace=WORKSPACE)
    repo = tmp_path / "out" / fleet
    # Zero hand edits: the written tree is exactly the generated tree.
    assert len(written) > 0
    for path in written:
        assert path.is_file()
    python = connector_builder_support.install_connector(repo, tmp_path)
    connector_builder_support.assert_passes_gates(python, repo, tmp_path)


# spec: US-CONNECTOR-BUILDER-R021
def test_skill_md_documents_the_brief_format_and_the_commands():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert skill.startswith("---\nname: connector-builder\n")
    assert "## The brief" in skill
    assert "## The five commands" in skill
    for term in ("--check-name", "--brief", "connector-name", "graph-check", "pre-commit run --all-files"):
        assert term in skill, term
    assert "kind: rest" in skill and "kind: cli" in skill and "joins:" in skill
    # The part-by-part build rules moved to the reference the skill names.
    assert "# How to build each part" not in skill
    assert "connector_build.md" in skill
    build = SKILL / "reference" / "connector_build.md"
    assert build.is_file()
    assert "# How to build each part" in build.read_text(encoding="utf-8")


# spec: US-CONNECTOR-BUILDER-R020.9
def test_the_overlap_search_refuses_a_connector_that_already_covers_the_brief(tmp_path):
    # A record class the manifest's descriptions already name as served refuses.
    brief = _rest_brief()
    brief["upstreams"][0]["record"] = {"class": "EarthquakeEvent", "parent": "Observation"}
    brief["joins"][0]["properties"][0]["domain"] = "EarthquakeEvent"
    brief["joins"][2]["properties"][0]["domain"] = "EarthquakeEvent"
    with pytest.raises(OverlapError) as error:
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "quake.yml", brief)), CATALOG, WORKSPACE)
    assert error.value.code == "OVERLAP_COVERED"
    assert "quaketrack-mcp" in str(error.value)
    assert "EarthquakeEvent" in str(error.value)
    assert "extend" in str(error.value) and "fewest connectors" in str(error.value)
    # The creative name is checked the same way before it renders: every domain
    # token already lives in one repository name of the manifest.
    covered = _rest_brief()
    covered["name"] = "quaketrack"
    out = tmp_path / "out"
    with pytest.raises(OverlapError) as error:
        scaffold_brief.scaffold(_write(tmp_path, "quaketrack.yml", covered), out, catalog=CATALOG, workspace=WORKSPACE)
    assert error.value.code == "OVERLAP_COVERED"
    assert "quaketrack-mcp" in str(error.value)
    # A refused brief writes nothing.
    assert not out.exists() or not any(out.rglob("*"))


# spec: US-CONNECTOR-BUILDER-R020.9
def test_the_overlap_search_refuses_when_the_workspace_manifest_does_not_load(tmp_path):
    broken = tmp_path / "broken.yml"
    broken.write_text("name: [not closed\n", encoding="utf-8")
    with pytest.raises(OverlapError) as error:
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "rest.yml", _rest_brief())), CATALOG, broken)
    assert error.value.code == "OVERLAP_UNAVAILABLE"
    missing = tmp_path / "missing.yml"
    with pytest.raises(OverlapError) as error:
        scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "rest2.yml", _rest_brief())), CATALOG, missing)
    assert error.value.code == "OVERLAP_UNAVAILABLE"
    # A manifest without connectors declares no overlap: generation proceeds.
    empty = tmp_path / "empty.yml"
    empty.write_text("name: An empty workspace\n", encoding="utf-8")
    files = scaffold_brief.tree(scaffold_brief.load(_write(tmp_path, "rest3.yml", _rest_brief())), CATALOG, empty)
    assert files
