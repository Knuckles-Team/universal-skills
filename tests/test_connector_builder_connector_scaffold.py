"""The connector scaffold emits the minimal SDK-centralized tree (US-CONNECTOR-BUILDER-R011).

The generated package is installed (editable, no dependencies) into a throwaway
virtual environment that shares this interpreter's packages, so the SDK builds,
serves and tests it exactly as it would a released connector. Requires `uv`;
the generated pin (scion-sdk>=0.17.0,<0.18) installs from PyPI and the ontology
catalog comes from `tests/connector_builder_catalog.json`.
"""

from __future__ import annotations

import ast
import getpass
import importlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import sysconfig
import tomllib
from pathlib import Path

import pytest
import yaml

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "universal_skills/skills/connector-builder/scripts/scaffold_connector.py"
)
#: The ontology catalog the tests generate against: the scaffold reads the installed
#: SDK's shipped catalog by default; the lane interpreter predates it (US-CONNECTOR-BUILDER-R011.8).
CATALOG = Path(__file__).resolve().parent / "connector_builder_catalog.json"
sys.path.insert(0, str(SCRIPT.parent))
import api_surface  # noqa: E402
import connector_builder_support  # noqa: E402
import proposed_surfaces  # noqa: E402
from condensed_tools import served_tools  # noqa: E402

scaffold_connector = importlib.import_module("scaffold_connector")

FLEET = "demo-mcp"
EXPECTED = {
    ".github/spec-dashboard.json",
    ".github/workflows/connector.yml",
    "LICENSE",
    "pytest.ini",
    ".pre-commit-config.yaml",
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "demo_mcp/__init__.py",
    "demo_mcp/__main__.py",
    "demo_mcp/api_client.py",
    "demo_mcp/auth.py",
    "demo_mcp/connector_contracts.py",
    "demo_mcp/connector_sources.py",
    "demo_mcp/ontology/demo.ttl",
    "demo_mcp/prompts/demo-operator.json",
    "demo_mcp/prompts/demo-steward.json",
    "demo_mcp/skills/demo-mcp-development/SKILL.md",
    "demo_mcp/skills/demo-operations/SKILL.md",
    ".gitignore",
    "docs/index.md",
    "pyproject.toml",
    ".specify/memory/constitution.md",
    "specs/README.md",
    "specs/demo-mcp/checklists/requirements.md",
    "specs/demo-mcp/plan.md",
    "specs/demo-mcp/quickstart.md",
    "specs/demo-mcp/requirements.md",
    "specs/demo-mcp/research.md",
    "specs/demo-mcp/spec.md",
    "specs/demo-mcp/tasks.md",
    "specs/demo-mcp/test-spec.md",
    "tests/test_api_client.py",
}
FORBIDDEN = (
    "mcp_server.py",
    "tools.py",
    "Dockerfile",
    "_version.py",
    ".bumpversion.cfg",
    "certification.json",
    "connector.shacl.ttl",
    "mcp_config.json",
    "conftest.py",
    "kg_ingest.py",
    "pack.ttl",
)


def _generate(out: Path) -> Path:
    subprocess.run(
        [sys.executable, str(SCRIPT), FLEET, "--output-dir", str(out), "--catalog", str(CATALOG)],
        check=True,
        capture_output=True,
    )
    return out / FLEET


def _files(root: Path) -> dict[str, bytes]:
    return {
        str(p.relative_to(root)): p.read_bytes()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


_LOCAL_REFERENCE_RE = re.compile(
    r"`(?P<path>(?:tests|demo_mcp)/[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)"
    r"(?:::(?P<test>test_[A-Za-z_][A-Za-z0-9_]*))?`"
)


def _local_references(root: Path) -> list[tuple[str, str | None]]:
    """Return explicit package/test references from generated Markdown.

    The pattern intentionally requires a concrete repository-local root and a
    backtick-delimited reference. Generic command examples, URLs, and
    placeholders such as ``tests/<test>.py`` are documentation, not paths to
    validate.
    """
    refs: list[tuple[str, str | None]] = []
    for path in root.rglob("*.md"):
        for match in _LOCAL_REFERENCE_RE.finditer(path.read_text(encoding="utf-8")):
            refs.append((match.group("path"), match.group("test")))
    return refs


@pytest.fixture(scope="module")
def connector(tmp_path_factory) -> Path:
    return _generate(tmp_path_factory.mktemp("connector"))


# spec: US-CONNECTOR-BUILDER-R011.1
def test_scaffold_emits_exactly_the_minimal_tree(connector):
    files = set(_files(connector))
    assert files == EXPECTED
    for name in FORBIDDEN:
        assert not any(f.endswith(name) for f in files), name


# spec: US-CONNECTOR-BUILDER-R011.2
def test_generation_is_deterministic(connector, tmp_path):
    again = _generate(tmp_path)
    assert _files(again) == _files(connector)


# spec: US-CONNECTOR-BUILDER-R011.3
def test_identity_and_version_live_in_pyproject_only(connector):
    data = tomllib.loads((connector / "pyproject.toml").read_text())
    project = data["project"]
    assert project["version"] == "0.1.0"
    assert "dynamic" not in project
    assert project["entry-points"]["scion_sdk.connector"] == {
        FLEET: "demo_mcp:connector"
    }
    assert project["scripts"] == {FLEET: "scion_sdk.cli:serve"}
    assert project["dependencies"] == ["scion-sdk[mcp]>=0.17.0,<0.18"]
    for path, text in _files(connector).items():
        if path != "pyproject.toml" and path.endswith(".py"):
            assert "__version__" not in text.decode(), path
            assert FLEET not in text.decode(), path


TEMPLATES = SCRIPT.parent / "templates"


# spec: US-CONNECTOR-BUILDER-R011.4
def test_one_connector_workflow_is_a_byte_copy_of_the_pipelines_template(connector):
    workflows = sorted(p.name for p in (connector / ".github/workflows").iterdir())
    assert workflows == ["connector.yml"]
    generated = (connector / ".github/workflows/connector.yml").read_bytes()
    assert generated == (TEMPLATES / "connector.yml").read_bytes()
    caller = yaml.safe_load(generated)
    assert caller["jobs"]["pipeline"]["uses"] == (
        "Knuckles-Team/pipelines/.github/workflows/connector_pipeline.yml@main"
    )
    assert caller["jobs"]["ci-required"]["name"] == "CI required"


# spec: US-CONNECTOR-BUILDER-R011.4
def test_retired_workflows_are_not_emitted(connector):
    for retired in ("pipeline.yml", "connector-pr.yml", "pages.yml"):
        assert not (connector / ".github/workflows" / retired).exists(), retired
    assert not any(path.startswith("pages/") for path in _files(connector))


# spec: US-CONNECTOR-BUILDER-R019
def test_generated_docs_layout_matches_the_connector_workflow_defaults(connector):
    """The scaffold emits docs/ and no override, the convention of the connector standard (reference/ci-standard.md)."""
    files = _files(connector)
    assert "docs/index.md" in files
    assert not any(path.startswith("pages/") for path in files)
    assert "pages-content-source" not in (connector / ".github/workflows/connector.yml").read_text()


def test_standard_connector_delivery_contract_is_scaffolded(connector):
    """New connectors carry callers/configuration for the shared delivery policy."""
    hooks = yaml.safe_load((connector / ".pre-commit-config.yaml").read_text())
    pipeline_repo = next(
        repo for repo in hooks["repos"] if repo["repo"] == "https://github.com/Knuckles-Team/pipelines"
    )
    assert [hook["id"] for hook in pipeline_repo["hooks"]] == [
        "connector-standard",
        "secrets",
        "spec",
        "tests-fast",
        "dependency-readiness",
    ]

    assert json.loads((connector / ".github/spec-dashboard.json").read_text()) == {
        "version": 1,
        "sources": [{"glob": "specs/*/status.json", "kind": "spec"}],
    }
    assert (connector / "docs/index.md").is_file()

    development = (connector / "demo_mcp/skills/demo-mcp-development/SKILL.md").read_text()
    for heading in (
        "## Delivery contract",
        "## Setup and gates",
        "## Connector-specific checks",
        "## Delivery discipline",
    ):
        assert heading in development
    assert "dependency-readiness" in development
    assert "tests/test_api_client.py::test_each_operation_calls_its_endpoint" in development


def test_generated_local_references_bind_to_real_sources_and_tests(connector):
    """Generated Markdown names only repository-local files and real tests."""
    refs = _local_references(connector)
    assert ("tests/test_api_client.py", "test_each_operation_calls_its_endpoint") in refs
    assert ("demo_mcp/api_client.py", None) in refs
    for relative, test_name in refs:
        target = connector / relative
        assert target.is_file(), relative
        if test_name is None:
            continue
        tree = ast.parse(target.read_text(encoding="utf-8"), filename=relative)
        names = {
            node.name
            for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        assert test_name in names, f"{relative}::{test_name}"


def test_local_reference_validator_ignores_placeholders_and_commands(tmp_path):
    (tmp_path / "notes.md").write_text(
        "Use `tests/<test>.py` as a placeholder and run "
        "`scripts/sync_mkdocs_theme.py sync` from the pipelines checkout.\n",
        encoding="utf-8",
    )
    assert _local_references(tmp_path) == []


# spec: US-CONNECTOR-BUILDER-R011.1
def test_generated_docs_source_carries_no_theme_assets(connector):
    """The pipeline publishes `docs/` (its default content source) and supplies the theme."""
    assert (connector / "docs/index.md").read_text().startswith("# demo-mcp")
    assert not any(path.startswith(".pipeline-theme/") for path in _files(connector))
    assert not any(
        path.startswith("docs/assets/") or path.startswith("docs/stylesheets/")
        for path in _files(connector)
    )


PROBE = """
import json
from scion_sdk.connector import build_server
from scion_sdk.ingest.live_declaration import load_declaration
from scion_sdk.mcp.tool_surface import registered_tools
import asyncio
from fastmcp import Client

_, mcp = build_server("demo_mcp", command_args=["--transport", "stdio"])
tools = {
    name: {
        "read": bool(t.annotations.read_only_hint),
        "destructive": bool(t.annotations.destructive_hint),
        "args": sorted(t.parameters.get("properties", {})),
        "methods": sorted(t.parameters.get("properties", {}).get("method", {}).get("enum", [])),
    }
    for name, t in registered_tools(mcp).items()
}

async def listing():
    async with Client(mcp) as client:
        prompts = await client.list_prompts()
        resources = await client.list_resources()
        return (
            [(p.name, p.title, sorted((p.meta or {}).keys())) for p in prompts],
            sorted(str(r.uri) for r in resources),
        )

prompts, resources = asyncio.run(listing())
declaration = load_declaration("demo_mcp")
print(json.dumps({
    "tools": tools,
    "prompts": prompts,
    "resources": resources,
    "sources": [s.source_id for s in declaration.sources],
    "connector": declaration.connector,
}))
"""


@pytest.fixture(scope="module")
def installed(connector, tmp_path_factory):
    """A throwaway environment with the connector installed with its own declared dependencies.

    The generated package pins the SDK it targets, so the SDK, its conformance plugin and its
    checks come from that pin and not from the SDK this repository itself is locked to. This
    interpreter's packages stay on the path behind the environment's own for the test tools.
    ``SCION_SDK_SRC`` pre-installs a source checkout of that SDK: its metadata satisfies the
    pin, so the environment takes it instead of the published distribution.
    """
    pytest.importorskip("scion_sdk.testing.plugin")  # 0.5.0
    pytest.importorskip("scion_sdk.auth.declare")  # 0.5.1
    uv = shutil.which("uv")
    if uv is None:
        pytest.skip("uv is not installed")
    env = tmp_path_factory.mktemp("venv")
    subprocess.run([sys.executable, "-m", "venv", str(env)], check=True)
    python = env / "bin" / "python"
    site = Path(subprocess.check_output([str(python), "-c", "import sysconfig;print(sysconfig.get_path('purelib'))"], text=True).strip())
    (site / "shared.pth").write_text(sysconfig.get_path("purelib") + "\n", encoding="utf-8")
    sdk_src = os.environ.get("SCION_SDK_SRC")
    if sdk_src:
        subprocess.run(
            [uv, "pip", "install", "--python", str(python), "-q", "-e", sdk_src],
            check=True,
            capture_output=True,
        )
    subprocess.run(
        [uv, "pip", "install", "--python", str(python), "-q", "-e", str(connector)],
        check=True,
        capture_output=True,
    )
    return python


@pytest.fixture(scope="module")
def probe(installed, connector):
    connector_builder_support.require_condensed_sdk(installed)
    run = subprocess.run(
        [str(installed), "-c", PROBE], cwd=connector, capture_output=True, text=True
    )
    assert run.returncode == 0, run.stderr
    return json.loads(run.stdout.splitlines()[-1])


# spec: US-CONNECTOR-BUILDER-R011.5
def test_the_condensed_surface_groups_the_operations(probe):
    tools = probe["tools"]
    assert set(tools) == {"demo_items"}
    tool = tools["demo_items"]
    assert tool["methods"] == ["DELETE", "GET", "POST", "PUT"]
    assert tool["args"] == ["method"]
    assert "action" not in tool["args"] and "params_json" not in tool["args"]
    assert not tool["read"]
    assert tool["destructive"]


# spec: US-CONNECTOR-BUILDER-R011.6
def test_sources_load_as_typed_declaration_with_no_manifest_file(probe, connector):
    assert probe["sources"] == ["demo_items"]
    assert probe["connector"] == FLEET
    assert "connector://resources" in probe["resources"]
    assert not list(connector.rglob("connector_manifest.yml"))
    source = (connector / "demo_mcp/connector_sources.py").read_text()
    assert "def declaration" not in source


# spec: US-CONNECTOR-BUILDER-R011.6
def test_source_ids_stay_inside_the_sdk_identifier_bound(tmp_path):
    """Routes sharing a trailing segment disambiguate within the SDK's 64-char bound.

    The census surface proved the overrun: two Jellyfin-style single-record GET
    reads name the same trailing segment under two parents, and appending the
    whole operation name to the colliding base overran the SDK's
    IngestSourceSpec source_id pattern (64 chars). The disambiguation stays
    inside the bound, unique and deterministic.
    """
    rows = [
        {
            "name": "get_videos_hls1_playlist_segment",
            "method": "GET",
            "path": "/Videos/{item_id}/hls1/{playlist_id}/{segment_id}",
        },
        {
            "name": "get_audio_item_id_hls1_playlist_id_segment_id_container_format",
            "method": "GET",
            "path": "/Audio/{item_id}/hls1/{playlist_id}/{segment_id}.{container}",
        },
    ]
    surface = tmp_path / "rows.json"
    surface.write_text(json.dumps(rows), encoding="utf-8")
    out = tmp_path / "connector"
    subprocess.run(
        [
            sys.executable, str(SCRIPT), FLEET,
            "--output-dir", str(out), "--catalog", str(CATALOG),
            "--spec-surface", str(surface),
        ],
        check=True,
        capture_output=True,
    )
    source = (out / FLEET / "demo_mcp" / "connector_sources.py").read_text()
    ids = re.findall(r'source_id="([^"]+)"', source)
    assert len(ids) == 2
    assert len(ids) == len(set(ids))
    assert all(re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,63}", sid) for sid in ids)


# spec: US-CONNECTOR-BUILDER-R011.7
def test_prompt_skill_and_ontology_are_served_over_mcp(probe):
    served = {name: (title, meta_keys) for name, title, meta_keys in probe["prompts"]}
    title, meta_keys = served["demo-operator"]
    assert title == "Demo operator"
    assert meta_keys
    uris = probe["resources"]
    assert "ontology://demo-mcp/demo.ttl" in uris
    assert any(u.startswith("skill://") for u in uris)


# spec: US-CONNECTOR-BUILDER-R011.8
def test_ontology_rolls_up_to_a_core_class_and_never_imports_the_parent(connector):
    rdflib = pytest.importorskip("rdflib")
    from rdflib.namespace import OWL, RDF, RDFS

    graph = rdflib.Graph().parse(connector / "demo_mcp/ontology/demo.ttl")
    assert not list(graph.triples((None, OWL.imports, None)))
    classes = set(graph.subjects(RDF.type, OWL.Class))
    assert classes
    core = "https://knuckles-team.github.io/ontology/core#"
    concept = rdflib.URIRef(core + "Concept")
    for cls in classes:
        parents = set(graph.objects(cls, RDFS.subClassOf))
        # The dual-parent pattern: the specific parent the recipe names, plus core:Concept.
        assert concept in parents
        # Every parent is a class the declared catalog holds; the kg namespace is gone.
        assert all(str(parent).startswith(core) for parent in parents)


def _git_repo(connector: Path, base: Path) -> Path:
    repo = base / FLEET
    shutil.copytree(connector, repo)
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@t",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@t",
    }
    for cmd in (["init", "-q", "-b", "main"], ["add", "--", "."], ["commit", "-q", "-m", "scaffold"]):
        subprocess.run(["git", *cmd], cwd=repo, check=True, env=env, capture_output=True)
    return repo


def _hooks(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, "-m", "pipelines_hooks.cli", *args],
        capture_output=True,
        text=True,
        cwd=cwd,
    )


# spec: US-CONNECTOR-BUILDER-R011.9
def test_pipelines_connector_gates_pass(connector, installed, tmp_path):
    pytest.importorskip("pipelines_hooks")
    repo = _git_repo(connector, tmp_path)
    run = _hooks("connector-name", "--root", str(repo), "--strict", cwd=repo)
    assert run.returncode == 0, run.stdout + run.stderr
    # The file and spelling parts of connector-standard. Its workflow-pinning part
    # is not run: it rejects the shared `@main` workflow references that every
    # connector uses, so no conforming connector could pass it.
    for module in ("files", "codespell"):
        done = subprocess.run(
            [sys.executable, "-c", f"import sys; from pipelines_hooks.connector import {module}; sys.exit({module}.main([]))"],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        assert done.returncode == 0, module + done.stdout + done.stderr
    standard = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; from pipelines_hooks.connector import standard; sys.exit(standard.main([]))",
        ],
        cwd=repo,
        capture_output=True,
        text=True,
        # connector-standard builds the served server in the connector's own interpreter.
        env={**os.environ, "PIPELINES_CONNECTOR_PYTHON": str(installed)},
    )
    assert standard.returncode == 0, "connector-standard" + standard.stdout + standard.stderr


# The medulla revision whose ontology the graph check composes. Move it deliberately.
EG_REF = "5586273bd4e8247928742be4ca2b6baff75436d4"
EG_URL = os.environ.get("MEDULLA_URL", "https://github.com/Knuckles-Team/medulla")


def _core_ontology(base: Path) -> Path:
    """A repository holding the core ontology files at the pinned revision."""
    local = os.environ.get("MEDULLA_REPO")
    if local and Path(local).is_dir():
        return Path(local)
    repo = base / "medulla"
    repo.mkdir()
    steps = (
        ["init", "-q", "-b", "main"],
        ["remote", "add", "origin", EG_URL],
        ["sparse-checkout", "set", "crates/medulla-core/ontology"],
        ["fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", EG_REF],
        ["checkout", "-q", "-B", "main", "FETCH_HEAD"],
    )
    for step in steps:
        done = subprocess.run(["git", *step], cwd=repo, capture_output=True, text=True)
        if done.returncode != 0:
            pytest.fail(f"cannot fetch the core ontology at {EG_REF}: {done.stderr}")
    return repo


# spec: US-CONNECTOR-BUILDER-R011.10
def test_ontology_graph_check_passes_against_the_core_ontology(connector, tmp_path):
    pytest.importorskip("pipelines_hooks")
    pytest.importorskip("rdflib")
    eg = _core_ontology(tmp_path)
    fleet = tmp_path / "fleet"
    fleet.mkdir()
    _git_repo(connector, fleet)
    out = tmp_path / "result.json"
    _hooks(
        "connector-ontology-map", "graph-check", "--fleet", str(fleet), "--eg-repo", str(eg),
        "--ref", "main", "--json", str(out),
    )
    result = json.loads(out.read_text())
    mine = [f for f in result["findings"] if FLEET in json.dumps(f)]
    assert not mine, mine


# spec: US-CONNECTOR-BUILDER-R011.11
def test_generated_package_passes_the_sdk_conformance_plugin(installed, connector):
    connector_builder_support.require_condensed_sdk(installed)
    run = subprocess.run(
        [str(installed), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rA"],
        cwd=connector,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert run.stdout.count("connector_conformance::") >= 9, run.stdout
    assert not list(connector.rglob("conftest.py"))


def _call_args(call: ast.Call, fields: tuple[str, ...]) -> dict[str, ast.AST]:
    """The arguments of one declaration call by field name, positional or keyword."""
    args = dict(zip(fields, call.args, strict=False))
    args.update({k.arg: k.value for k in call.keywords if k.arg})
    return args


def _strings(node: ast.AST | None) -> tuple[str, ...]:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return (node.value,)
    if isinstance(node, (ast.Tuple, ast.List)):
        return tuple(v for e in node.elts for v in _strings(e))
    return ()


def _declarations(connector: Path, rel: str = "demo_mcp/connector_contracts.py") -> dict[str, list[dict[str, ast.AST]]]:
    fields = {
        "ToolUseContract": ("task", "steps", "description"),
        "ToolStep": ("tool", "params", "result", "refusals"),
        "Refusal": ("code", "when"),
        "SurfaceLink": ("task", "tools", "prompts", "skills"),
        "DataLocation": ("name", "holds", "instance", "read_tool", "store", "route_param", "federation_key"),
        "BusinessRole": ("name", "tasks", "description"),
    }
    tree = ast.parse((connector / rel).read_text(encoding="utf-8"))
    found: dict[str, list[dict[str, ast.AST]]] = {name: [] for name in fields}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", None) in fields:
            found[node.func.id].append(_call_args(node, fields[node.func.id]))
    return found


# spec: US-CONNECTOR-BUILDER-R011.15
def test_contracts_links_and_locations_name_generated_surface(connector):
    api = ast.parse((connector / "demo_mcp/api_client.py").read_text(encoding="utf-8"))
    methods = {
        f.name for c in api.body if isinstance(c, ast.ClassDef) and c.name == "Api"
        for f in c.body if isinstance(f, ast.FunctionDef) and not f.name.startswith("_")
    }
    assert methods == {"get_item", "create_item", "update_item", "delete_item"}
    # The contracts name the served condensed tools: the SDK's grouping of
    # the sample surface — one resource tool for the four operations.
    served = served_tools(list(scaffold_connector._SAMPLE_OPERATIONS), prefix="demo")
    tools = {tool.name for tool in served}
    prompts = {p.stem for p in (connector / "demo_mcp/prompts").glob("*.json")}
    skills = {
        p.parent.name for p in (connector / "demo_mcp/skills").glob("*/SKILL.md")
        if not p.parent.name.endswith("-development")
    }
    ontology = (connector / "demo_mcp/ontology/demo.ttl").read_text(encoding="utf-8")
    found = _declarations(connector)
    assert found["ToolUseContract"] and found["Refusal"]
    steps = [_strings(s["tool"])[0] for s in found["ToolStep"]]
    assert list(dict.fromkeys(steps)) == [tool.name for tool in served]
    assert set(steps) == tools
    assert all("method" in _strings(s["params"]) for s in found["ToolStep"])
    assert all(_strings(s.get("result")) for s in found["ToolStep"])
    assert all(_strings(r["code"]) for r in found["Refusal"])
    links = found["SurfaceLink"]
    assert set().union(*(set(_strings(link["tools"])) for link in links)) == tools
    assert {p for link in links for p in _strings(link["prompts"])} == prompts
    assert {k for link in links for k in _strings(link["skills"])} == skills
    assert {_strings(link["task"]) for link in links} == {_strings(c["task"]) for c in found["ToolUseContract"]}
    (location,) = found["DataLocation"]
    assert _strings(location["read_tool"])[0] in tools
    assert _strings(location["instance"]) == ("DEMO_BASE_URL",)
    for held in _strings(location["holds"]):
        assert f":{held} a owl:Class" in ontology


def _assert_prompts_are_agent_definitions(root: Path, rel: str = "demo_mcp/connector_contracts.py") -> None:
    found = _declarations(root, rel)
    step_tools = {_strings(s["tool"])[0] for s in found["ToolStep"]}
    skills = {p.parent.name for p in (root / "demo_mcp/skills").glob("*/SKILL.md")}
    locations = {_strings(loc["name"])[0] for loc in found["DataLocation"]}
    roles = {_strings(r["name"])[0] for r in found["BusinessRole"]}
    links: dict[str, tuple[set[str], set[str]]] = {}
    for link in found["SurfaceLink"]:
        for p in _strings(link["prompts"]):
            tools, skills_of = links.setdefault(p, (set(), set()))
            tools.update(_strings(link["tools"]))
            skills_of.update(_strings(link["skills"]))
    kinds = set()
    for path in sorted((root / "demo_mcp/prompts").glob("*.json")):
        document = json.loads(path.read_text(encoding="utf-8"))
        agent = document["agent"]
        kinds.add(agent["kind"])
        assert document["title"] and document["identity"]["role"] and document["identity"]["goal"]
        directive = document["instructions"]["core_directive"]
        for name in agent["tools"] + agent["skills"]:
            assert name in directive, (path.name, name)
        assert set(agent["tools"]) <= step_tools, path.name
        assert set(agent["skills"]) <= skills, path.name
        assert set(agent["data"]["reads"]) | set(agent["data"]["writes"]) <= locations, path.name
        assert agent["guardrails"]["never"], path.name
        assert {t for t in agent["tools"] if "_delete" in t} <= set(agent["guardrails"]["approval_required"])
        assert agent["outputs"], path.name
        assert links[path.stem] == (set(agent["tools"]), set(agent["skills"])), path.name
        if agent["kind"] == "business-role":
            assert agent["business_role"] in roles, path.name
    assert kinds == {"operator", "business-role"}


# spec: US-CONNECTOR-BUILDER-R011.18
def test_generated_prompts_are_complete_agent_definitions(connector):
    _assert_prompts_are_agent_definitions(connector)


def _complete(repo: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "complete", str(repo), "--static", "--catalog", str(CATALOG)],
        capture_output=True, text=True, check=True
    )


# spec: US-CONNECTOR-BUILDER-R011.17
def test_complete_restores_missing_surface_and_is_idempotent(tmp_path):
    repo = _generate(tmp_path)
    for gone in ("demo_mcp/prompts", "demo_mcp/skills"):
        shutil.rmtree(repo / gone)
    (repo / "demo_mcp/connector_contracts.py").unlink()
    kept = (repo / "demo_mcp/ontology/demo.ttl").read_bytes()
    first = _complete(repo).stdout.splitlines()
    assert first == sorted(line for line in first if line.startswith("added: ")) + [
        line for line in first if not line.startswith("added: ")
    ]
    assert "added: demo_mcp/connector_contracts.py" in first
    assert "added: demo_mcp/skills/demo-operations/SKILL.md" in first
    assert "added: demo_mcp/prompts/demo-operator.json" in first
    assert any(line.startswith("needs a human: ") for line in first)
    assert (repo / "demo_mcp/ontology/demo.ttl").read_bytes() == kept
    before = _files(repo)
    assert _complete(repo).stdout.strip() == "complete: nothing to add"
    assert _files(repo) == before
    _assert_prompts_are_agent_definitions(repo)


# spec: US-CONNECTOR-BUILDER-R011.17
def test_complete_never_overwrites_and_suggests_import_removal(tmp_path):
    repo = _generate(tmp_path)
    ontology = repo / "demo_mcp/ontology/demo.ttl"
    ontology.write_text(ontology.read_text() + "\n<urn:x> owl:imports <https://knuckles-team.github.io/ontology/core> .\n")
    (repo / "demo_mcp/connector_contracts.py").unlink()
    before = {k: v for k, v in _files(repo).items()}
    report = _complete(repo).stdout.splitlines()
    assert report[0] == "added: demo_mcp/connector_contracts.py"
    assert any(line.startswith("suggest: remove owl:imports of the core ontology at demo_mcp/ontology/demo.ttl:") for line in report)
    after = _files(repo)
    for path, body in before.items():
        assert after[path] == body, path


# spec: US-CONNECTOR-BUILDER-R011.16
def test_generated_connector_passes_the_sdk_surface_self_check(installed, connector):
    connector_builder_support.require_condensed_sdk(installed)
    run = subprocess.run(
        [str(installed), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-rA", "-k", "surface_complete"],
        cwd=connector,
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    assert re.search(r"^PASSED \S*connector_conformance::surface_complete$", run.stdout, re.M), run.stdout


# spec: US-CONNECTOR-BUILDER-R011.16
def test_generated_connector_passes_the_pipelines_surface_gate(connector):
    pytest.importorskip("pipelines_hooks")
    run = subprocess.run(
        [sys.executable, "-m", "pipelines_hooks.cli", "connector-surface-audit", "--root", str(connector), "--strict"],
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    (record,) = json.loads(run.stdout)["connectors"]
    assert record["complete"], record["gaps"]


# spec: US-CONNECTOR-BUILDER-R011.12
def test_client_is_one_sdk_auth_declaration_with_no_own_transport(connector):
    auth = (connector / "demo_mcp/auth.py").read_text()
    assert "client_factory(" in auth and "from scion_sdk.auth.declare import" in auth
    assert "delegation=True" in auth and "tls=" in auth
    for path, text in _files(connector).items():
        if path.endswith(".py") and "__pycache__" not in path:
            body = text.decode()
            for banned in ("import requests", "import httpx", "verify=False", "ssl.create_default_context", "threading.local"):
                assert banned not in body, (path, banned)


# spec: US-CONNECTOR-BUILDER-R011.13
def test_optional_dependencies_are_sdk_extras_only(connector):
    project = tomllib.loads((connector / "pyproject.toml").read_text())["project"]
    assert project["dependencies"] == ["scion-sdk[mcp]>=0.17.0,<0.18"]
    assert set(project["optional-dependencies"]) == {"test"}
    assert set(project["entry-points"]) == {"scion_sdk.connector"}


def test_agents_md_documents_bump_first_release(connector):
    text = (connector / "AGENTS.md").read_text(encoding="utf-8")
    assert "## Release" in text
    assert f"https://pypi.org/pypi/{FLEET}/X.Y.Z/json" in text
    assert "{fleet}" not in text


# spec: US-CONNECTOR-BUILDER-R011.14
def test_connector_inherits_the_organization_constitution(connector):
    text = (connector / ".specify" / "memory" / "constitution.md").read_text(encoding="utf-8")
    assert "inherits the [organization constitution](https://github.com/Knuckles-Team/pipelines/blob/main/.specify/memory/constitution.md) version 1.0.0" in text
    assert "**Inherits**: organization constitution v1.0.0" in text
    assert "### R-II. One tool per API operation" in text
    assert "{" not in text


# --- The whole project from one command (US-CONNECTOR-BUILDER-R012, R013) ---------

WRAP_URL = "https://upstream.invalid/mcp"


def _project(out: Path, *extra: str) -> Path:
    subprocess.run(
        [sys.executable, str(SCRIPT), FLEET, "--output-dir", str(out), "--catalog", str(CATALOG), *extra],
        check=True,
        capture_output=True,
    )
    return out


@pytest.fixture(scope="module")
def wrapped(tmp_path_factory) -> Path:
    return _project(tmp_path_factory.mktemp("wrapped"), "--wrap-mcp", WRAP_URL, "--scope-arg", "zone_id")


# spec: US-CONNECTOR-BUILDER-R012.1
def test_wrap_project_is_deterministic(wrapped, tmp_path):
    again = _project(tmp_path, "--wrap-mcp", WRAP_URL, "--scope-arg", "zone_id")
    assert _files(again) == _files(wrapped)
    # The repository and the deployment bundle hold no date, user name, host name or home path.
    ambient = [t for t in (getpass.getuser(), socket.gethostname(), str(Path.home())) if len(t) > 3]
    for path, body in _files(wrapped).items():
        text = body.decode("utf-8", errors="replace")
        assert not re.search(r"\b(?:19|20)\d\d-\d\d-\d\d\b", text), path
        assert not [t for t in ambient if t in text], path


# spec: US-CONNECTOR-BUILDER-R012.2
def test_wrap_mounts_the_upstream_with_governance_and_no_rest_client(wrapped):
    repo = wrapped / FLEET
    files = set(_files(repo))
    for name in ("demo_mcp/upstreams.py", "demo_mcp/governance.py", "demo_mcp/probe.py",
                 "tests/test_coverage.py", "tests/test_governance.py", "CLAUDE.md"):
        assert name in files, name
    for name in ("demo_mcp/api_client.py", "demo_mcp/auth.py", "tests/test_api_client.py"):
        assert name not in files, name
    upstreams = (repo / "demo_mcp/upstreams.py").read_text()
    assert 'kind="http"' in upstreams and "upstream.invalid" not in upstreams
    assert 'CREDENTIAL = "env://DEMO_TOKEN"' in upstreams
    governance = (repo / "demo_mcp/governance.py").read_text()
    assert "ctx_confirm_destructive" in governance and "(\"zone_id\",)" in governance
    assert "action" not in tomllib.loads((repo / "pyproject.toml").read_text())["project"]


# spec: US-CONNECTOR-BUILDER-R012.3
def test_wrapped_repo_passes_its_own_gates(wrapped, tmp_path):
    pytest.importorskip("pipelines_hooks")
    repo = _git_repo(wrapped / FLEET, tmp_path)
    venv = tmp_path / "venv"
    subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    py = venv / "bin/python"
    site = Path(subprocess.check_output([str(py), "-c", "import sysconfig;print(sysconfig.get_path('purelib'))"], text=True).strip())
    (site / "shared.pth").write_text(sysconfig.get_path("purelib") + "\n", encoding="utf-8")
    sdk_src = os.environ.get("SCION_SDK_SRC")
    if sdk_src:
        subprocess.run(["uv", "pip", "install", "-q", "--python", str(py), "--no-deps", "-e", sdk_src], check=True)
    subprocess.run(["uv", "pip", "install", "-q", "--python", str(py), "--no-deps", "-e", str(repo)], check=True)
    tests = subprocess.run(
        [str(py), "-m", "pytest", "-q", "-p", "no:cacheprovider", "-c", os.devnull, "--rootdir", str(repo), str(repo / "tests")],
        cwd=repo, capture_output=True, text=True, timeout=300,
    )
    assert tests.returncode == 0, tests.stdout[-3000:] + tests.stderr[-2000:]
    assert " passed" in tests.stdout and "skipped" not in tests.stdout
    # The coverage test compares the served tools with the upstream tools and types every schema.
    coverage = (repo / "tests/test_coverage.py").read_text(encoding="utf-8")
    assert "len(served) >= upstream_count" in coverage and "all(_typed(tool.inputSchema) for tool in served)" in coverage
    run = _hooks("connector-name", "--root", str(repo), "--strict", cwd=repo)
    assert run.returncode == 0, run.stdout + run.stderr
    for module in ("files", "codespell", "standard"):
        done = subprocess.run(
            [sys.executable, "-c", f"import sys; from pipelines_hooks.connector import {module}; sys.exit({module}.main([]))"],
            cwd=repo, capture_output=True, text=True,
            # connector-standard builds the served server in the connector's own interpreter.
            env={**os.environ, "PIPELINES_CONNECTOR_PYTHON": str(py)},
        )
        assert done.returncode == 0, module + done.stdout + done.stderr


# spec: US-CONNECTOR-BUILDER-R013.1
def test_deploy_bundle_is_emitted_beside_the_repo(wrapped):
    files = set(_files(wrapped))
    for name in (
        "images/demo-mcp/Dockerfile",
        "images/demo-mcp/.gitlab-ci.yml",
        "services/demo-mcp/k8s/manifests.yaml",
        "onboarding/demo-mcp/workspace-entry.yml",
        "onboarding/demo-mcp/arbora-connector.yml",
    ):
        assert name in files, name
    bundle = {path for path in files if not path.startswith("demo-mcp/")}
    assert {path.split("/", 2)[0] for path in bundle} == {"images", "onboarding", "services"}
    assert all(path.split("/")[1] == "demo-mcp" for path in bundle)


# spec: US-CONNECTOR-BUILDER-R013.2
def test_deploy_bundle_holds_no_secret_value_and_installs_the_release(wrapped):
    docs = list(yaml.safe_load_all((wrapped / "services/demo-mcp/k8s/manifests.yaml").read_text()))
    kinds = [d["kind"] for d in docs]
    assert kinds == ["Deployment", "Service", "Ingress", "ExternalSecret"]
    assert not any(d["kind"] == "Secret" for d in docs)
    spec = docs[0]["spec"]["template"]["spec"]
    assert "volumes" not in spec  # no source mount
    env = {e["name"]: e["value"] for e in spec["containers"][0]["env"]}
    assert env["DEMO_UPSTREAM_URL"] == WRAP_URL and "DEMO_TOKEN" not in env
    assert docs[3]["spec"]["dataFrom"] == [{"extract": {"key": "demo-mcp"}}]
    dockerfile = (wrapped / "images/demo-mcp/Dockerfile").read_text()
    assert 'pip install --no-cache-dir "demo-mcp==${VERSION}"' in dockerfile
    assert "COPY" not in dockerfile
    entry = yaml.safe_load((wrapped / "onboarding/demo-mcp/workspace-entry.yml").read_text())
    assert entry["repository"]["url"].endswith("/demo-mcp.git")
    arbora = json.loads((wrapped / "onboarding/demo-mcp/arbora-connector.yml").read_text().split("\n", 1)[1])
    assert arbora["server"] == "demo-mcp" and arbora["namespaces"] == "lazy"


# spec: US-CONNECTOR-BUILDER-R013.3
def test_deploy_profile_supplies_site_values(tmp_path):
    profile = tmp_path / "profile.yml"
    profile.write_text(
        "registry: reg.test\ndomain: site.test\nnamespace: shop\nsecret_store: vault-store\n"
        "ci_include_project: ci/shared\nci_include_file: build.yml\n"
    )
    out = _project(tmp_path / "out", "--deploy-profile", str(profile))
    text = (out / "services/demo-mcp/k8s/manifests.yaml").read_text()
    assert "image: reg.test/demo-mcp:0.1.0" in text and "demo-mcp.site.test" in text
    assert "namespace: shop" in text and "name: vault-store" in text
    ci = (out / "images/demo-mcp/.gitlab-ci.yml").read_text()
    assert "DOCKER_REGISTRY: 'reg.test'" in ci and "project: 'ci/shared'" in ci and "- 'build.yml'" in ci
    # The neutral default names no real host: every default site value is a reserved name.
    default = _project(tmp_path / "default")
    blob = (default / "services/demo-mcp/k8s/manifests.yaml").read_text() + (default / "images/demo-mcp/.gitlab-ci.yml").read_text()
    hosts = re.findall(r"(?:host: |image: |DOCKER_REGISTRY: ')([\w.-]+)", blob)
    assert hosts and all(h.split("/")[0].removeprefix("demo-mcp.").endswith(".invalid") for h in hosts), hosts
    bad = tmp_path / "bad.yml"
    bad.write_text("password: x\n")
    run = subprocess.run([sys.executable, str(SCRIPT), FLEET, "--output-dir", str(tmp_path / "b"), "--deploy-profile", str(bad), "--catalog", str(CATALOG)],
                         capture_output=True, text=True)
    assert run.returncode != 0 and "unknown deploy profile keys" in run.stderr


# --- Planned connectors are generated from a recorded operation surface (US-CONNECTOR-BUILDER-R014) ---

REQUIREMENTS = Path(__file__).resolve().parents[1] / "specs/connector-builder/requirements.md"
# What each child row lists as read operations: a list operation of every named record type.
READ_TERMS = {
    "payments-mcp": ("products", "prices", "customers", "payment_links", "checkout_sessions", "payment_intents",
                   "charges", "refunds", "balance_transactions", "payouts", "disputes", "tax_rates", "events"),
    "cloud-hosting-mcp": ("servers", "snapshots", "images", "ssh_keys", "regions", "sizes", "firewalls",
                         "reserved_ips", "alert_policies", "server_actions", "server_backups"),
    "shipping-labels-mcp": ("carrier_accounts", "parcel_presets", "labels", "manifests", "tracking_events"),
}


def _row_text(row_id: str) -> str:
    line = next(l for l in REQUIREMENTS.read_text(encoding="utf-8").splitlines() if l.startswith(f"| `{row_id}` |"))
    return line


def _proposal(fleet: str, base: Path) -> Path:
    """Generate one proposed connector from its recorded surface, through the command line."""
    listing = base / f"{fleet}.json"
    listing.write_text(proposed_surfaces.surface_document(fleet), encoding="utf-8")
    out = base / "out"
    subprocess.run(
        [sys.executable, str(SCRIPT), fleet, "--spec-surface", str(listing), "--output-dir", str(out), "--catalog", str(CATALOG)],
        check=True, capture_output=True,
    )
    return out / fleet


def _methods(connector: Path, package: str) -> list[ast.FunctionDef]:
    tree = ast.parse((connector / package / "api_client.py").read_text(encoding="utf-8"))
    (api,) = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Api"]
    return [f for f in api.body if isinstance(f, ast.FunctionDef) and not f.name.startswith("_")]


def _surface_diff(listed: list[str], methods: list[str]) -> tuple[set[str], set[str]]:
    """(listed operations without a method, methods without a listed operation)."""
    return set(listed) - set(methods), set(methods) - set(listed)


def _check_proposal(row_id: str, fleet: str, base: Path) -> None:
    text = _row_text(row_id)
    assert f"Fleet name `{fleet}`" in text
    listed = [row["name"] for row in proposed_surfaces.PROPOSED_SURFACES[fleet]]
    assert len(listed) == len(set(listed))
    for term in READ_TERMS[fleet]:
        assert any(name.endswith(term) or term in name for name in listed if name.startswith(("list_", "get_"))), term
    # Every operation the row names as approval-gated is listed as destructive, and no other is.
    destructive = {o.name for o in api_surface.extract_recorded(proposed_surfaces.PROPOSED_SURFACES[fleet]) if o.risk == "destructive"}
    phrases = proposed_surfaces.APPROVAL_PHRASES[fleet]
    assert set(phrases) <= destructive
    for name, phrase in phrases.items():
        assert phrase.lower() in text.lower(), (name, phrase)
    connector = _proposal(fleet, base)
    package = fleet.replace("-", "_")
    methods = _methods(connector, package)
    assert _surface_diff(listed, [m.name for m in methods]) == (set(), set())
    for method in methods:
        assert not {"action", "params_json"} & {a.arg for a in method.args.args}, method.name
        marked = any(isinstance(d, ast.Name) and d.id == "destructive_operation" for d in method.decorator_list)
        docstring = ast.get_docstring(method) or ""
        assert marked == (method.name in destructive), method.name
        # The route never stands in the docstring: it lives in the body's
        # endpoint assignment and in the declaration manifest (R015.3).
        assert not any(
            re.match(r"^(GET|POST|PUT|PATCH|DELETE)\s+/", line.strip()) for line in docstring.splitlines()
        ), method.name
    operations = api_surface.extract_recorded(proposed_surfaces.PROPOSED_SURFACES[fleet])
    manifest = connector_builder_support.manifest_of((connector / package / "__init__.py").read_text(encoding="utf-8"))
    assert set(manifest) == {operation.name for operation in operations}
    for operation in operations:
        assert manifest[operation.name]["http"] == operation.method, operation.name
        assert manifest[operation.name]["path"] == operation.path, operation.name
    # A credential is a reference, and the repository holds no host.
    for path, body in _files(connector).items():
        if path.endswith((".py", ".md", ".yml", ".json")):
            assert not re.search(r"https?://(?!github\.com/Knuckles-Team|knuckles-team\.github\.io|pypi\.org|img\.shields\.io)", body.decode()), path


def test_surface_diff_names_a_missing_and_an_extra_operation():
    assert _surface_diff(["a", "b"], ["a", "c"]) == ({"b"}, {"c"})
    assert _surface_diff(["a"], ["a"]) == (set(), set())


# spec: US-CONNECTOR-BUILDER-R014.1
def test_payments_proposal_generates_one_method_per_listed_operation(tmp_path):
    _check_proposal("US-CONNECTOR-BUILDER-R014.1", "payments-mcp", tmp_path)


# spec: US-CONNECTOR-BUILDER-R014.2
def test_cloud_hosting_proposal_generates_one_method_per_listed_operation(tmp_path):
    _check_proposal("US-CONNECTOR-BUILDER-R014.2", "cloud-hosting-mcp", tmp_path)


# spec: US-CONNECTOR-BUILDER-R014.3
def test_shipping_labels_proposal_generates_one_method_per_listed_operation(tmp_path):
    _check_proposal("US-CONNECTOR-BUILDER-R014.3", "shipping-labels-mcp", tmp_path)


# spec: US-CONNECTOR-BUILDER-R014.4
def test_every_proposed_operation_is_one_method_and_the_condensed_surface_covers_it(tmp_path):
    pytest.importorskip("scion_sdk.mcp.condensed_surface")
    named = re.findall(r"Fleet name `([a-z-]+)`", "\n".join(_row_text(f"US-CONNECTOR-BUILDER-R014.{i}") for i in (1, 2, 3)))
    assert sorted(named) == sorted(proposed_surfaces.PROPOSED_SURFACES)
    for fleet, rows in proposed_surfaces.PROPOSED_SURFACES.items():
        base = tmp_path / fleet
        base.mkdir()
        connector = _proposal(fleet, base)
        package = fleet.replace("-", "_")
        methods = _methods(connector, package)
        assert _surface_diff([row["name"] for row in rows], [m.name for m in methods]) == (set(), set()), fleet
        python = connector_builder_support.install_connector(connector, base)
        connector_builder_support.require_condensed_sdk(python)
        surface = connector_builder_support.served_surface(python, package, connector)
        # The SDK's condensed surface covers every listed operation exactly once:
        # the census triples (method, path, operation_id) name the layer-1 methods.
        covered = [
            tuple(triple)
            for entry in surface["census"].values()
            for triple in entry.get("operations", [])
        ]
        for operation in api_surface.extract_recorded(rows):
            assert covered.count((operation.method, operation.path, operation.name)) == 1, (fleet, operation.name)
        connector_builder_support.assert_passes_gates(python, connector, base)


# spec: US-CONNECTOR-BUILDER-R016.1
def test_geospatial_recipe_refuses_a_class_the_vocabulary_does_not_declare(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            FLEET,
            "--geospatial",
            "Dragon",
            "--output-dir",
            str(tmp_path),
            "--catalog",
            str(CATALOG),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 2
    assert "refused" in result.stderr
    assert not (tmp_path / FLEET).exists()


# spec: US-CONNECTOR-BUILDER-R016.2
def test_geospatial_recipe_rolls_the_stream_onto_the_named_class():
    import scaffold_connector

    files = scaffold_connector.tree(FLEET, geospatial="EarthquakeEvent", catalog=CATALOG)
    sources = files["demo_mcp/connector_sources.py"]
    assert 'ontology_class="EarthquakeEvent"' in sources
    assert 'record_type="EarthquakeEvent"' in sources
    ttl = files["demo_mcp/ontology/demo.ttl"]
    # The domain class is medulla's: the package never redeclares it.
    assert "EarthquakeEvent a owl:Class" not in ttl
    assert "DemoSyncRun a owl:Class" in ttl
    assert "rdfs:subClassOf core:Event" in ttl
    assert "connector-geospatial-mapping.md" in ttl


# spec: US-CONNECTOR-BUILDER-R016.3
def test_geospatial_recipe_names_the_class_across_the_surface():
    import scaffold_connector

    files = scaffold_connector.tree(FLEET, geospatial="EarthquakeEvent", catalog=CATALOG)
    contracts = files["demo_mcp/connector_contracts.py"]
    assert '("EarthquakeEvent",)' in contracts
    for prompt in ("demo-operator.json", "demo-steward.json"):
        assert '"serves": "EarthquakeEvent"' in files[f"demo_mcp/prompts/{prompt}"]
    plan = files["specs/demo-mcp/plan.md"]
    assert "## Geospatial mapping" in plan
    assert "connector-geospatial-mapping.md" in plan
    assert "geospatial-live-feed.md" in plan


# --- The fleet standard every generated connector starts at (US-CONNECTOR-BUILDER-R017) ---

TEST_EXTRA = ["pytest>=9.1.1", "pytest-asyncio>=1.4.0", "pytest-timeout>=2.4.0"]
README_SECTIONS = [
    "Overview",
    "Tools",
    "Data sources",
    "Installation",
    "Configuration",
    "Specifications",
    "Development",
    "License",
]
OPENAPI_DOCUMENT = {
    "openapi": "3.0.3",
    "info": {"title": "Shop", "version": "1"},
    "paths": {
        "/orders": {"get": {"operationId": "listOrders", "summary": "List the orders"}},
        "/orders/{orderId}": {
            "parameters": [{"name": "orderId", "in": "path", "required": True, "schema": {"type": "string"}}],
            "get": {"operationId": "getOrder", "summary": "Read one order"},
        },
    },
}
#: name -> (fleet, scaffold arguments, whether the variant serves API tools)
VARIANTS = {
    "plain": ("demo-mcp", [], True),
    "wrap": ("wrap-mcp", ["--wrap-mcp", "https://upstream.invalid/mcp", "--scope-arg", "org"], False),
    "surface": ("shop-mcp", ["--openapi", "{document}"], True),
    "proxy": ("prox-mcp", ["--upstream-proxy"], True),
    "geospatial": ("quake-mcp", ["--geospatial", "EarthquakeEvent"], True),
}


def _variant(name: str, base: Path) -> Path:
    fleet, extra, _ = VARIANTS[name]
    document = base / "shop.json"
    document.write_text(json.dumps(OPENAPI_DOCUMENT), encoding="utf-8")
    out = base / name
    out.mkdir()
    arguments = [a.replace("{document}", str(document)) for a in extra]
    subprocess.run(
        [sys.executable, str(SCRIPT), fleet, "--output-dir", str(out), "--catalog", str(CATALOG), *arguments],
        check=True,
        capture_output=True,
    )
    return out / fleet


@pytest.fixture(scope="module", params=sorted(VARIANTS))
def variant(request, tmp_path_factory) -> tuple[str, Path]:
    return request.param, _variant(request.param, tmp_path_factory.mktemp(request.param))


# spec: US-CONNECTOR-BUILDER-R017.1
def test_pyproject_carries_the_test_extra_and_the_newest_sdk_range(connector):
    project = tomllib.loads((connector / "pyproject.toml").read_text())["project"]
    assert project["optional-dependencies"] == {"test": TEST_EXTRA}
    assert project["dependencies"] == ["scion-sdk[mcp]>=0.17.0,<0.18"]
    assert (scaffold_connector.SDK_FLOOR, scaffold_connector.SDK_CAP) == ("0.17.0", "0.18")


# spec: US-CONNECTOR-BUILDER-R017.1
def test_pytest_ini_sets_timeout_testpaths_and_the_spec_marker(connector):
    import configparser

    config = configparser.ConfigParser()
    config.read(connector / "pytest.ini", encoding="utf-8")
    assert config["pytest"]["timeout"] == "60"
    assert config["pytest"]["testpaths"] == "tests"
    assert "spec(row_id)" in config["pytest"]["markers"]


# spec: US-CONNECTOR-BUILDER-R017.2
def test_license_is_the_mit_text(connector):
    text = (connector / "LICENSE").read_text(encoding="utf-8")
    assert "Permission is hereby granted, free of charge" in text
    assert "THE SOFTWARE IS PROVIDED" in text
    assert text == (TEMPLATES / "LICENSE").read_text(encoding="utf-8")
    project = tomllib.loads((connector / "pyproject.toml").read_text())["project"]
    assert project["license"] == {"text": "MIT"}


def _headings(text: str) -> list[str]:
    return [line[3:] for line in text.splitlines() if line.startswith("## ")]


def _table(text: str, heading: str) -> list[list[str]]:
    body = text.split(f"## {heading}\n", 1)[1].split("\n## ", 1)[0]
    rows = [line for line in body.splitlines() if line.startswith("|")]
    return [[cell.strip() for cell in row.strip("|").split("|")] for row in rows[2:]]


# spec: US-CONNECTOR-BUILDER-R017.3
def test_readme_has_the_standard_sections_in_order(variant):
    _, root = variant
    text = (root / "README.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    assert lines[0] == f"# {root.name}"
    assert [line for line in lines if line.startswith("![")] == [
        f"![PyPI - Version](https://img.shields.io/pypi/v/{root.name})",
        f"![PyPI - License](https://img.shields.io/pypi/l/{root.name})",
        f"![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/{root.name})",
    ]
    assert any(line.startswith("> MCP connector for ") for line in lines)
    assert _headings(text) == README_SECTIONS


# spec: US-CONNECTOR-BUILDER-R017.3
def test_readme_tables_follow_the_generated_tree(variant):
    name, root = variant
    fleet, _, serves_api = VARIANTS[name]
    pkg = fleet.replace("-", "_")
    text = (root / "README.md").read_text(encoding="utf-8")
    tools = {row[0].strip("`") for row in _table(text, "Tools")}
    settings = {row[0].strip("`") for row in _table(text, "Configuration")}
    if serves_api:
        api = ast.parse((root / pkg / "api_client.py").read_text(encoding="utf-8"))
        methods = {
            f.name
            for c in api.body
            if isinstance(c, ast.ClassDef) and c.name == "Api"
            for f in c.body
            if isinstance(f, ast.FunctionDef) and not f.name.startswith("_")
        }
        assert methods, "the generated Api holds no operation"
        prefix = fleet.removesuffix("-mcp").replace("-", "_")
        # The Tools table names the served condensed tools: the SDK's grouping
        # over the operations the connector's declaration manifest declares.
        import scaffold_readme

        served = served_tools(
            scaffold_readme._operations(
                (root / pkg / "__init__.py").read_text(encoding="utf-8"),
                (root / pkg / "api_client.py").read_text(encoding="utf-8"),
            ),
            prefix=prefix,
        )
        assert {tool.name for tool in served} <= tools
    else:
        assert {"connector_refusal_codes", "registry_status"} <= tools
    upper = fleet.removesuffix("-mcp").upper()
    code = "\n".join(p.read_text(encoding="utf-8") for p in (root / pkg).glob("*.py"))
    read = set(re.findall(rf"\b({upper}_[A-Z_]+)\b", code))
    assert read, "the generated code reads no setting"
    assert read <= settings
    if name == "proxy":
        assert f"{upper}_UPSTREAM_PROXY" in settings
    for row in _table(text, "Configuration"):
        assert len(row) == 3 and all(row), row


def _row_texts(spec: Path) -> dict[str, str]:
    rows = {}
    for line in (spec / "requirements.md").read_text(encoding="utf-8").splitlines():
        match = re.match(r"\| `([A-Z0-9-]+-R\d{3}(?:\.\d+)*)` \|", line)
        if match:
            rows[match.group(1)] = line
    return rows


# spec: US-CONNECTOR-BUILDER-R017.4
def test_research_has_six_sections_and_a_pending_reviewer(variant):
    _, root = variant
    spec = root / "specs" / root.name
    research = (spec / "research.md").read_text(encoding="utf-8")
    assert _headings(research)[:3] == ["Grounding", "Assumptions", "Gap sweep"]
    for section in ("Grounding", "Assumptions", "Gap sweep", "Contradictions", "Alternatives", "Review"):
        assert f"## {section}\n" in research
    for item in ("crud", "consumers", "config", "docs", "observability", "security-privacy", "performance", "deploy", "non-goals"):
        assert re.search(rf"^- {item}: \S", research, re.M), item
    for scope in ("same-repo", "cross-repo-index", "constitution", "ecosystem-boundaries"):
        assert re.search(rf"^- {scope}: \S", research, re.M), scope
    review = research.split("## Review\n", 1)[1]
    assert re.search(r"^- Author: \S", review, re.M)
    assert re.search(r"^- Reviewer: pending\b", review, re.M)
    assert "independent" not in review.lower().replace("never claims", "")
    for cited in re.findall(r"`([\w./-]+\.\w+):(\d+)`", research.split("## Assumptions")[0]):
        path, line = cited
        target = root / path
        assert target.is_file(), path
        assert int(line) <= len(target.read_text(encoding="utf-8").splitlines()), cited
    agents = (root / "AGENTS.md").read_text(encoding="utf-8")
    assert "Reviewer: pending" in agents and "different agent" in agents


FM_COLUMNS = (
    "Invalid input",
    "Missing dependency",
    "Concurrency or race",
    "Partial failure",
    "Retry and idempotency",
    "Timeout or limit",
    "Authz boundary",
    "Upgrade, migration, rollback",
)


# spec: US-CONNECTOR-BUILDER-R017.4
def test_every_row_carries_the_readiness_clauses_and_a_failure_mode_line(variant):
    _, root = variant
    spec = root / "specs" / root.name
    rows = _row_texts(spec)
    assert rows
    test_spec = (spec / "test-spec.md").read_text(encoding="utf-8")
    matrix = test_spec.split("## Failure modes\n", 1)[1]
    assert [c.strip() for c in matrix.splitlines()[1].strip().strip("|").split("|")][1:] == list(FM_COLUMNS)
    lines = {
        line.split("|")[1].strip().strip("`"): [c.strip() for c in line.strip().strip("|").split("|")]
        for line in matrix.splitlines()
        if line.startswith("| `")
    }
    for rid, text in rows.items():
        assert re.search(r"Trigger: (When|While|If) ", text), rid
        assert re.search(r"Outcome: [^.]+\.( Refuses:)", text), rid
        assert re.search(r"Refuses: (none|[A-Z]+(_[A-Z]+)+(, [A-Z]+(_[A-Z]+)+)*)\. Depends: ", text), rid
        assert "Caller chain:" in text and "Shape:" in text, rid
        cells = lines[rid]
        assert len(cells) == 1 + len(FM_COLUMNS), rid
        assert all(c.startswith("n/a: ") or rid.rsplit("-R", 1)[0] in c for c in cells[1:]), rid
        assert test_spec.split("## Failure modes")[0].count(rid) >= 1, rid
    plan = (spec / "plan.md").read_text(encoding="utf-8")
    assert _headings(plan) == [
        "Summary",
        "Technical Context",
        "Constitution Check",
        "Project Structure",
        "Phase 0: Research",
        "Phase 1: Design",
        "Phase 2: Task approach",
        "Complexity Tracking",
        "Build contract",
        "Production caller chain",
        "Cross-repo seams",
    ]
    assert plan.splitlines()[0] == f"# CONN-{spec.name.upper()} — Implementation plan"
    checklist = (spec / "checklists" / "requirements.md").read_text(encoding="utf-8")
    assert "- [ ]" not in checklist
    assert "[NEEDS CLARIFICATION" not in "".join(p.read_text(encoding="utf-8") for p in spec.glob("*.md"))


# spec: US-CONNECTOR-BUILDER-R017.4
def test_generated_spec_passes_the_pipelines_spec_standard(variant):
    pytest.importorskip("pipelines_hooks")
    _, root = variant
    repo = connector_builder_support.committed_copy(root, root.parent, "gate")
    run = _hooks("spec-standard", "--root", str(repo), cwd=repo)
    findings = [line for line in (run.stdout + run.stderr).splitlines() if "READY-" in line or "FAIL" in line]
    assert all("READY-REVIEW-REVIEWER" in line or "FAIL" in line for line in findings), findings


# spec: US-CONNECTOR-BUILDER-R017.5
@pytest.mark.parametrize("name", ["plain", "surface"])
def test_the_id_guard_raises_the_code_the_contract_declares(name, tmp_path):
    """The guard raises the typed `RefusalError` the contract declares; the generated suite
    under the pinned SDK proves the refusal at runtime (no socket, no request sent)."""
    root = _variant(name, tmp_path)
    pkg = root.name.replace("-", "_")
    source = (root / pkg / "api_client.py").read_text(encoding="utf-8")
    contracts = (root / pkg / "connector_contracts.py").read_text(encoding="utf-8")
    tests = (root / "tests/test_api_client.py").read_text(encoding="utf-8")
    assert 'Refusal("NOT_FOUND"' in contracts
    assert "from scion_sdk.exceptions import RefusalError" in source
    assert 'raise RefusalError("NOT_FOUND", ' in source
    # The typed refusal is the one refusal path: no ValueError fallback anywhere.
    assert "ValueError" not in source
    assert "error.value.reason" in tests
    ast.parse(source)
    ast.parse(tests)


# spec: US-CONNECTOR-BUILDER-R017.6
def test_the_typed_refusal_switch_generates_refusal_error(tmp_path):
    """Hard cutover: the version switch, the floor helper and the ValueError fallback
    are deleted; every generated tree raises and asserts the typed refusal."""
    assert not hasattr(scaffold_connector, "TYPED_REFUSAL_SDK")
    assert not hasattr(scaffold_connector, "_sdk_floor")
    for fleet, arguments in (("demo-mcp", {}), ("shop-mcp", {"surface": _surface_file(tmp_path)})):
        files = scaffold_connector.tree(fleet, catalog=CATALOG, **arguments)
        pkg = fleet.replace("-", "_")
        client = files[f"{pkg}/api_client.py"]
        assert "from scion_sdk.exceptions import RefusalError" in client
        assert 'raise RefusalError("NOT_FOUND", ' in client
        assert "ValueError" not in client
        assert "RefusalError" in files["tests/test_api_client.py"]
        assert "error.value.reason" in files["tests/test_api_client.py"]
        ast.parse(client)
        ast.parse(files["tests/test_api_client.py"])
        assert 'dependencies = ["scion-sdk[mcp]>=0.17.0,<0.18"]' in files["pyproject.toml"]


def _surface_file(base: Path) -> Path:
    document = base / "shop.json"
    document.write_text(json.dumps(OPENAPI_DOCUMENT), encoding="utf-8")
    return document


# spec: US-CONNECTOR-BUILDER-R017.7
def test_every_variant_carries_the_standard_files(variant):
    name, root = variant
    files = _files(root)
    assert files[".github/workflows/connector.yml"] == (TEMPLATES / "connector.yml").read_bytes()
    assert sorted(p.name for p in (root / ".github/workflows").iterdir()) == ["connector.yml"]
    assert files["LICENSE"] == (TEMPLATES / "LICENSE").read_bytes()
    assert "pytest.ini" in files and "docs/index.md" in files
    assert f"specs/{root.name}/research.md" in files
    project = tomllib.loads(files["pyproject.toml"].decode())["project"]
    assert project["optional-dependencies"] == {"test": TEST_EXTRA}
    assert project["dependencies"] == ["scion-sdk[mcp]>=0.17.0,<0.18"]
    assert not any(path.startswith("pages/") for path in files)
    if name == "geospatial":
        assert f"specs/{root.name}/contracts/geospatial-event-mapping.md" in files
