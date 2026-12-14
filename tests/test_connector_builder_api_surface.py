"""Connector tools are generated from an API description (US-CONNECTOR-BUILDER-R015).

The extractor and the generator are pure functions, so most rows are proven in
process. One test installs a generated connector into a throwaway environment and
runs it through the shared gates, exactly as the other scaffold tests do.
"""

from __future__ import annotations

import ast
import importlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import yaml

SCRIPTS = Path(__file__).resolve().parents[1] / "universal_skills/skills/connector-builder/scripts"
SCRIPT = SCRIPTS / "scaffold_connector.py"
CATALOG = Path(__file__).resolve().parent / "connector_builder_catalog.json"
sys.path.insert(0, str(SCRIPTS))

import api_surface  # noqa: E402
import connector_builder_support  # noqa: E402
import scaffold_connector  # noqa: E402
import scaffold_surface  # noqa: E402

FLEET = "shop-mcp"
PKG = "shop_mcp"

DOCUMENT = {
    "openapi": "3.0.3",
    "info": {"title": "Shop", "version": "1"},
    "paths": {
        "/orders": {
            "get": {
                "operationId": "listOrders",
                "summary": "List the orders of the shop",
                "parameters": [
                    {"name": "limit", "in": "query", "schema": {"type": "integer"}},
                    {"$ref": "#/components/parameters/Status"},
                ],
            },
            "post": {
                "operationId": "createOrder",
                "summary": 'Create an order with "quotes" & {braces}',
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {
                                "type": "object",
                                "required": ["customerId"],
                                "properties": {"customerId": {"type": "string"}, "total": {"type": "number"}},
                            }
                        }
                    },
                },
            },
        },
        "/orders/{orderId}": {
            "parameters": [{"name": "orderId", "in": "path", "required": True, "schema": {"type": "string"}}],
            "get": {"operationId": "getOrder", "summary": "Read one order"},
            "delete": {"summary": "Delete an order"},
        },
        "/orders/{orderId}/refund": {
            "post": {"operationId": "refundOrder", "x-destructive": True, "summary": "Refund an order"},
        },
        "/health": {"get": {}},
    },
    "components": {
        "parameters": {"Status": {"name": "status", "in": "query", "schema": {"type": "string"}}},
    },
}
NAMES = ["list_orders", "create_order", "get_order", "delete_orders_by_order_id", "refund_order", "get_health"]


def _document(tmp_path: Path, document: dict | list | None = None, name: str = "shop.json") -> Path:
    path = tmp_path / name
    path.write_text(json.dumps(DOCUMENT if document is None else document), encoding="utf-8")
    return path


def _generate(out: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), FLEET, "--output-dir", str(out), "--catalog", str(CATALOG), *args],
        check=check,
        capture_output=True,
        text=True,
    )


def _files(root: Path) -> dict[str, bytes]:
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}


def _methods(source: str) -> list[ast.FunctionDef]:
    (api,) = [n for n in ast.parse(source).body if isinstance(n, ast.ClassDef) and n.name == "Api"]
    return [f for f in api.body if isinstance(f, ast.FunctionDef) and not f.name.startswith("_")]


# spec: US-CONNECTOR-BUILDER-R015.1
def test_extractor_lists_one_operation_per_path_and_method():
    operations = api_surface.extract_openapi(DOCUMENT)
    assert [o.name for o in operations] == NAMES
    by_name = {o.name: o for o in operations}
    assert [(o.method, o.path) for o in operations][:3] == [
        ("GET", "/orders"), ("POST", "/orders"), ("GET", "/orders/{orderId}"),
    ]
    # A local `$ref` parameter and a path-level parameter are arguments of the operation.
    assert [(p.name, p.wire, p.type, p.required, p.place) for p in by_name["list_orders"].params] == [
        ("limit", "limit", "int", False, "query"),
        ("status", "status", "str", False, "query"),
    ]
    assert [(p.name, p.wire, p.place) for p in by_name["get_order"].params] == [("order_id", "orderId", "path")]
    # The properties of a JSON body are typed arguments, the required one first.
    assert [(p.name, p.wire, p.type, p.required) for p in by_name["create_order"].params] == [
        ("customer_id", "customerId", "str", True), ("total", "total", "float", False),
    ]
    # No operationId: the verb and the path name the operation.
    assert by_name["delete_orders_by_order_id"].path == "/orders/{orderId}"


# spec: US-CONNECTOR-BUILDER-R015.1
def test_a_recorded_list_gives_the_same_operation_shape(tmp_path):
    rows = [
        {"name": "get_item", "method": "get", "path": "/items/{id}"},
        {"name": "add_item", "method": "POST", "path": "/items", "body": ["name", "count?:integer"], "query": ["dry_run:boolean"]},
        {"name": "stop_item", "method": "POST", "path": "/items/{id}/actions", "fixed": {"type": "stop"}, "destructive": True},
        {"name": "unlink_group", "method": "DELETE", "path": "/groups/{id}/share/{group_id}"},
    ]
    operations = api_surface.load_surface(_document(tmp_path, rows, "rows.json"))
    assert [o.name for o in operations] == ["get_item", "add_item", "stop_item", "unlink_group"]
    add = operations[1]
    assert [(p.name, p.type, p.required, p.place) for p in add.params] == [
        ("name", "str", True, "body"), ("dry_run", "bool", False, "query"), ("count", "int", False, "body"),
    ]
    assert operations[2].fixed == (("type", "stop"),) and operations[2].risk == "destructive"
    # The bare `id` whose record name is another placeholder's argument keeps
    # its own name: the two arguments never collide (US-CONNECTOR-BUILDER-R015.1).
    assert [(p.name, p.wire, p.place) for p in operations[3].params] == [
        ("id", "id", "path"), ("group_id", "group_id", "path"),
    ]
    yaml_path = tmp_path / "shop.yaml"
    yaml_path.write_text(yaml.safe_dump(DOCUMENT, sort_keys=False), encoding="utf-8")
    assert [o.name for o in api_surface.load_surface(yaml_path)] == NAMES


# spec: US-CONNECTOR-BUILDER-R015.1
def test_a_recorded_route_pattern_escape_resolves_to_the_wire_path(tmp_path):
    rows = [
        {"name": "find_packages", "method": "GET", "path": "/v2/FindPackagesById\\(\\)"},
        {"name": "get_order", "method": "GET", "path": "/orders/{orderId}"},
    ]
    operations = api_surface.load_surface(_document(tmp_path, rows, "rows.json"))
    assert [o.path for o in operations] == ["/v2/FindPackagesById()", "/orders/{orderId}"]
    assert [p.name for p in operations[1].params] == ["order_id"]


# spec: US-CONNECTOR-BUILDER-R015.2
def test_risk_classes_follow_the_verb_and_each_refusal_writes_nothing(tmp_path):
    risks = {o.name: o.risk for o in api_surface.extract_openapi(DOCUMENT)}
    assert risks == {
        "list_orders": "read", "create_order": "write", "get_order": "read",
        "delete_orders_by_order_id": "destructive", "refund_order": "destructive", "get_health": "read",
    }
    refused = {
        "SURFACE_UNSUPPORTED_VERSION": {"swagger": "2.0", "paths": {}},
        "SURFACE_NO_OPERATIONS": {"openapi": "3.0.0", "paths": {}},
        "SURFACE_DUPLICATE_OPERATION": {
            "openapi": "3.0.0",
            "paths": {"/a": {"get": {"operationId": "same"}}, "/b": {"get": {"operationId": "same"}}},
        },
        "SURFACE_EXTERNAL_REF": {
            "openapi": "3.0.0",
            "paths": {"/a": {"get": {"parameters": [{"$ref": "https://elsewhere.invalid/p.json"}]}}},
        },
        "SURFACE_PARAM_COLLISION": {
            "openapi": "3.0.0",
            "paths": {"/a/{id}": {"get": {"parameters": [{"name": "A-Id", "in": "query"}]}}},
        },
        "SURFACE_ACTION_ARGUMENT": {
            "openapi": "3.0.0",
            "paths": {"/a": {"get": {"parameters": [{"name": "action", "in": "query"}]}}},
        },
    }
    for code, document in refused.items():
        with pytest.raises(api_surface.SurfaceError) as raised:
            api_surface.extract_openapi(document)
        assert raised.value.code == code, code
        out = tmp_path / code.lower()
        run = _generate(out, "--openapi", str(_document(tmp_path, document, f"{code}.json")), check=False)
        assert run.returncode == 2 and code in run.stderr, (code, run.stderr)
        assert not out.exists() or not list(out.rglob("*")), code
    unreadable = _generate(tmp_path / "unreadable", "--openapi", str(tmp_path / "missing.json"), check=False)
    assert unreadable.returncode == 2 and "SURFACE_UNREADABLE" in unreadable.stderr
    bad_row = api_surface.SurfaceError
    with pytest.raises(bad_row):
        api_surface.extract_recorded([{"name": "x", "method": "FETCH", "path": "/x"}])
    both = _generate(tmp_path / "both", "--openapi", str(_document(tmp_path)), "--spec-surface", str(_document(tmp_path)), check=False)
    assert both.returncode == 2 and "exclusive" in both.stderr
    wrap = _generate(tmp_path / "wrap", "--wrap-mcp", "https://upstream.invalid/mcp", "--spec-surface", str(_document(tmp_path)), check=False)
    assert wrap.returncode == 2 and "exclusive" in wrap.stderr


def _api(tmp_path: Path):
    """The generated `Api` class, imported from a generated repository, and its operations."""
    out = tmp_path / "gen"
    _generate(out, "--openapi", str(_document(tmp_path)))
    source = (out / FLEET / PKG / "api_client.py").read_text(encoding="utf-8")
    namespace: dict = {}
    exec(compile(source, "api_client.py", "exec"), namespace)  # noqa: S102 - generated client under test
    return namespace["Api"], source, out


# spec: US-CONNECTOR-BUILDER-R015.2
def test_destructive_name_tokens_match_the_sdk_classification():
    from scion_sdk.mcp import action_dispatch

    assert api_surface.DESTRUCTIVE_TOKENS == action_dispatch._DESTRUCTIVE_ACTION_TOKENS
    unassign = api_surface.extract_recorded([{"name": "unassign_ip", "method": "POST", "path": "/ips/{ip}/actions"}])
    assert unassign[0].risk == "destructive"


# spec: US-CONNECTOR-BUILDER-R015.3
def test_generated_api_sends_each_operation_and_is_deterministic(tmp_path):
    api, source, out = _api(tmp_path)
    methods = _methods(source)
    assert [m.name for m in methods] == NAMES
    for method in methods:
        names = {a.arg for a in method.args.args}
        assert not {"action", "params_json"} & names, method.name
        docstring = ast.get_docstring(method) or ""
        operation = next(o for o in api_surface.extract_openapi(DOCUMENT) if o.name == method.name)
        # The route never stands in the docstring: it lives in the body's
        # endpoint assignment and in the declaration manifest (R015.3).
        assert not any(
            re.match(r"^(GET|HEAD|POST|PUT|PATCH|DELETE)\s+/", line.strip()) for line in docstring.splitlines()
        ), docstring
        assert '"' not in docstring and "{braces}" not in docstring
        body = ast.get_source_segment(source, method) or ""
        assert re.search(r"^\s*endpoint = ", body, re.M), method.name
        decorated = [d.id for d in method.decorator_list if isinstance(d, ast.Name)]
        assert (decorated == ["destructive_operation"]) == (operation.risk == "destructive"), method.name
    # The declaration manifest names every operation with its verb and raw source path.
    manifest = connector_builder_support.manifest_of((out / FLEET / PKG / "__init__.py").read_text(encoding="utf-8"))
    assert set(manifest) == set(NAMES)
    for operation in api_surface.extract_openapi(DOCUMENT):
        entry = manifest[operation.name]
        assert entry["http"] == operation.method, operation.name
        assert entry["path"] == operation.path, operation.name
        assert "owner_approval_required" not in entry, operation.name
    http = MagicMock()
    client = api(http)
    client.list_orders(limit=5)
    http.get.assert_called_once_with("/orders", params={"limit": 5})
    http.reset_mock()
    client.create_order("c-1")
    http.post.assert_called_once_with("/orders", json={"customerId": "c-1"})  # the unset optional is not sent
    http.reset_mock()
    client.get_order("o 1")
    assert http.get.call_args.args == ("/orders/o 1",)
    http.reset_mock()
    client.delete_orders_by_order_id("o-1")
    assert http.delete.call_args.args == ("/orders/o-1",)
    http.reset_mock()
    client.refund_order("o-1")
    assert http.post.call_args.args == ("/orders/o-1/refund",)
    # An empty reply is an empty object, a decoded reply is returned as decoded.
    empty = MagicMock()
    empty.get.return_value.content = b""
    assert api(empty).get_health() == {}
    full = MagicMock()
    full.get.return_value.content = b"{}"
    full.get.return_value.json.return_value = {"ok": True}
    assert api(full).get_health() == {"ok": True}
    # The same input writes the same bytes and holds no date, user or host name.
    again = tmp_path / "again"
    _generate(again, "--openapi", str(_document(tmp_path)))
    assert _files(again / FLEET) == _files(out / FLEET)
    operations = api_surface.extract_openapi(DOCUMENT)
    assert scaffold_surface.api_client(scaffold_connector._names(FLEET), operations, "shop.json") == source
    assert scaffold_surface.module_init(scaffold_connector._names(FLEET), operations) == (
        out / FLEET / PKG / "__init__.py"
    ).read_text(encoding="utf-8")


# spec: US-CONNECTOR-BUILDER-R015.3
def test_manifest_declares_each_route_and_the_owner_approval_flags(tmp_path):
    rows = [
        {"name": "merge_project", "method": "POST", "path": "/projects/{id}/merge"},
        {"name": "cancel_merge_project", "method": "POST", "path": "/projects/{id}/merge/cancel"},
        {"name": "list_merge_requests", "method": "GET", "path": "/projects/{id}/merge_requests"},
        {"name": "find_packages_by_id", "method": "GET", "path": "/packages/nuget/v2/FindPackagesById\\(\\)"},
    ]
    out = tmp_path / "gen"
    _generate(out, "--spec-surface", str(_document(tmp_path, rows, "rows.json")))
    init = (out / FLEET / PKG / "__init__.py").read_text(encoding="utf-8")
    manifest = connector_builder_support.manifest_of(init)
    assert set(manifest) == {row["name"] for row in rows}
    assert manifest["merge_project"]["http"] == "POST"
    # The SDK's own flag rule: a merge write carries the owner-approval flag;
    # a cancel of one and a read never do.
    assert manifest["merge_project"]["owner_approval_required"] is True
    assert "owner_approval_required" not in manifest["cancel_merge_project"]
    assert "owner_approval_required" not in manifest["list_merge_requests"]
    assert "owner_approval_required" not in manifest["find_packages_by_id"]
    # The route literals resolve a recorded route pattern's escapes to the
    # wire path (US-CONNECTOR-BUILDER-R015.1): the manifest and the client
    # alike serve `/packages/nuget/v2/FindPackagesById()`, not the pattern's
    # backslash-escaped form.
    assert manifest["find_packages_by_id"]["path"] == "/packages/nuget/v2/FindPackagesById()"
    source = (out / FLEET / PKG / "api_client.py").read_text(encoding="utf-8")
    namespace: dict = {}
    exec(compile(source, "api_client.py", "exec"), namespace)  # noqa: S102 - generated client under test
    http = MagicMock()
    namespace["Api"](http).find_packages_by_id()
    assert http.get.call_args.args == ("/packages/nuget/v2/FindPackagesById()",)


# spec: US-CONNECTOR-BUILDER-R015.3
def test_endpoint_constants_keep_their_route_on_one_line(tmp_path):
    # A name that would push its assignment past the line limit is shortened
    # until the assignment sits on one line — the shape that keeps the
    # constant's name on the path's line (R015.3); two shortenings that
    # collide take a numeric suffix; a literal too long to leave room for any
    # name keeps the full name and the wrapped form.
    rows = [
        {"name": "post_users_authenticate_with_quick_connect", "method": "POST", "path": "/Users/example/AuthenticateQuickConnect"},
        {"name": "get_users_item_local_trailers_statistics", "method": "GET", "path": "/Users/example/Items/1/LocalTrailers/Statistics"},
        {"name": "get_users_item_local_trailers_catalog", "method": "GET", "path": "/Users/example/Items/2/LocalTrailers/Statistics"},
        {"name": "get_long_static_route", "method": "GET", "path": "/api/" + "x" * 72},
        {"name": "get_health", "method": "GET", "path": "/health"},
    ]
    out = tmp_path / "gen"
    _generate(out, "--spec-surface", str(_document(tmp_path, rows, "rows.json")))
    init = (out / FLEET / PKG / "__init__.py").read_text(encoding="utf-8")
    test_source = (out / FLEET / "tests" / "test_api_client.py").read_text(encoding="utf-8")
    # The quick-connect name stands its assignment at 96 columns; the
    # shortened constant holds it on one line of 87, in the module and in
    # the client tests alike.
    shaped = "endpoint_post_users_authenticate_with_quick"
    assignment = f'{shaped} = "/Users/example/AuthenticateQuickConnect"'
    assert len(assignment) == 87 and assignment in init and assignment in test_source
    assert f"        {shaped}," in test_source
    # The two trailers shorten to the same name; the second takes the suffix.
    assert 'endpoint_get_users_item_local = "/Users/example/Items/1/LocalTrailers/Statistics"' in init
    assert 'endpoint_get_users_item_local_2 = "/Users/example/Items/2/LocalTrailers/Statistics"' in init
    assert "        endpoint_get_users_item_local_2," in test_source
    # A literal too long to leave room for any name keeps the full name and
    # the wrapped form the formatter holds; a name that fits keeps its form.
    assert "endpoint_get_long_static_route = (" in init
    assert f'    "/api/{("x" * 72)}"' in init
    assert 'endpoint_get_health = "/health"' in init
    # The manifest names the same constants and every route resolves through
    # its constant byte-equal to the source path.
    manifest = connector_builder_support.manifest_of(init)
    assert set(manifest) == {row["name"] for row in rows}
    for row in rows:
        assert manifest[row["name"]]["path"] == row["path"], row["name"]
    # The same input writes the same bytes.
    again = tmp_path / "again"
    _generate(again, "--spec-surface", str(_document(tmp_path, rows, "rows.json")))
    assert _files(again / FLEET) == _files(out / FLEET)


# spec: US-CONNECTOR-BUILDER-R015.4
def test_openapi_connector_serves_the_condensed_surface_and_passes_the_gates(tmp_path):
    pytest.importorskip("scion_sdk.mcp.condensed_surface")
    out = tmp_path / "gen"
    _generate(out, "--openapi", str(_document(tmp_path)))
    connector = out / FLEET
    files = set(_files(connector))
    # Every file that named the sample operations now names the extracted ones.
    for rel in (f"{PKG}/__init__.py", f"{PKG}/api_client.py", f"{PKG}/connector_contracts.py", f"{PKG}/connector_sources.py",
                "tests/test_api_client.py", f"{PKG}/skills/shop-operations/SKILL.md",
                f"{PKG}/prompts/shop-operator.json", f"{PKG}/prompts/shop-steward.json"):
        assert rel in files, rel
        text = (connector / rel).read_text(encoding="utf-8")
        assert "get_item" not in text and "delete_item" not in text, rel
    plan = (connector / f"specs/{FLEET}/plan.md").read_text(encoding="utf-8")
    assert "shop.json" in plan and str(tmp_path) not in plan
    python = connector_builder_support.install_connector(connector, tmp_path)
    connector_builder_support.require_condensed_sdk(python)
    surface = connector_builder_support.served_surface(python, PKG, connector)
    operations = api_surface.extract_openapi(DOCUMENT)
    # The condensed surface covers every extracted operation exactly once:
    # the census triples (method, path, operation_id) name the layer-1 methods.
    covered = [
        tuple(triple)
        for entry in surface["census"].values()
        for triple in entry.get("operations", [])
    ]
    for operation in operations:
        assert covered.count((operation.method, operation.path, operation.name)) == 1, operation.name
    # Every served operation tool carries its method parameter and the
    # annotations the SDK derives from the method set: read-only when every
    # method is GET or HEAD, destructive when DELETE is present. A resource
    # with sub-actions also carries its action enum — the standard's shape.
    for name, tool in surface["tools"].items():
        methods = tool["methods"]
        if "method" not in tool["args"]:
            continue
        assert "params_json" not in tool["args"], name
        read_only = all(method in ("GET", "HEAD") for method in methods)
        assert tool["read"] == read_only, name
        assert tool["destructive"] == (not read_only and "DELETE" in methods), name
    connector_builder_support.assert_passes_gates(python, connector, tmp_path)
    # The generated tree keeps the repository's ruff hooks clean (R015.4):
    # the endpoint assignments, the defs and the path guards are emitted in
    # the shapes ruff-format holds.
    uvx = shutil.which("uvx")
    if uvx is None:
        pytest.skip("uvx is not installed")
    for arguments in (("format", "--diff"), ("check",)):
        run = subprocess.run(
            [uvx, "ruff@0.16.0", *arguments, "."],
            cwd=connector, capture_output=True, text=True, timeout=600,
        )
        assert run.returncode == 0, f"ruff {arguments[0]}: {run.stdout + run.stderr}"


def _import_upstreams(root: Path, monkeypatch, **env: str):
    """The generated `upstreams` module and connector, imported fresh under the given settings."""
    for key in ("SHOP_UPSTREAM_PROXY", "SHOP_UPSTREAM_URL", "SHOP_UPSTREAM_FINGERPRINT", "SHOP_TLS_PROFILE"):
        monkeypatch.delenv(key, raising=False)
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    monkeypatch.syspath_prepend(str(root))
    for name in [m for m in sys.modules if m == PKG or m.startswith(f"{PKG}.")]:
        del sys.modules[name]
    importlib.invalidate_caches()
    try:
        return importlib.import_module(f"{PKG}.upstreams"), importlib.import_module(PKG).connector
    finally:
        for name in [m for m in sys.modules if m == PKG or m.startswith(f"{PKG}.")]:
            del sys.modules[name]


# spec: US-CONNECTOR-BUILDER-R015.5
def test_upstream_proxy_is_off_by_default_and_switches_per_connector(tmp_path, monkeypatch):
    plain = tmp_path / "plain"
    _generate(plain, "--openapi", str(_document(tmp_path)))
    assert not (plain / FLEET / PKG / "upstreams.py").exists()
    assert "upstreams" not in (plain / FLEET / PKG / "__init__.py").read_text(encoding="utf-8")

    with_proxy = tmp_path / "with-proxy"
    _generate(with_proxy, "--openapi", str(_document(tmp_path)), "--upstream-proxy")
    repo = with_proxy / FLEET
    module_text = (repo / PKG / "upstreams.py").read_text(encoding="utf-8")
    assert not re.search(r"https?://", module_text), "the repository ships no upstream host"
    assert "SHOP_UPSTREAM_PROXY" in module_text and "SHOP_UPSTREAM_URL" in module_text
    assert "upstreams=UPSTREAMS" in (repo / PKG / "__init__.py").read_text(encoding="utf-8")
    readme = (repo / "README.md").read_text(encoding="utf-8")
    assert "`SHOP_UPSTREAM_PROXY`" in readme and "off by default" in readme

    off, connector = _import_upstreams(repo, monkeypatch)
    assert off.UPSTREAMS == () and connector.upstreams == ()
    url = "https://upstream.invalid/mcp"
    assert _import_upstreams(repo, monkeypatch, SHOP_UPSTREAM_URL=url)[0].UPSTREAMS == ()  # a URL alone is not the switch
    assert _import_upstreams(repo, monkeypatch, SHOP_UPSTREAM_PROXY="true")[0].UPSTREAMS == ()  # the switch needs a URL
    on, connector = _import_upstreams(repo, monkeypatch, SHOP_UPSTREAM_PROXY="true", SHOP_UPSTREAM_URL=url)
    (declared,) = connector.upstreams
    assert declared.name == on.NAMESPACE and declared.url == url and declared.credential == "env://SHOP_TOKEN"
    assert _import_upstreams(repo, monkeypatch, SHOP_UPSTREAM_PROXY="false", SHOP_UPSTREAM_URL=url)[0].UPSTREAMS == ()
    # The proxy only adds an upstream to the API tools; it never replaces the client.
    assert [m.name for m in _methods((repo / PKG / "api_client.py").read_text(encoding="utf-8"))] == NAMES

    both = _generate(tmp_path / "both", "--wrap-mcp", "https://upstream.invalid/mcp", "--upstream-proxy", check=False)
    assert both.returncode != 0 and "--upstream-proxy" in both.stderr
