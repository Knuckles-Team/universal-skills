#!/usr/bin/env python3
"""Generate the minimal SDK-centralized connector tree (US-CONNECTOR-BUILDER-R011).

    python3 scaffold_connector.py example-mcp --output-dir /path/to/output
    python3 scaffold_connector.py complete /path/to/existing-connector   (alias: upgrade)

The output holds only what is specific to one connector: its tools, its
vendor-client constructor, its prompts, skills and ontology, its specs, its
minimal Pages source and its delivery callers. The SDK owns the server, the
tests, the version, the health route and the ontology shapes. The shared
pipelines workflows own gate and release implementations; this scaffold emits
only the connector-owned references to them.
Output is deterministic: the same arguments yield byte-identical files, and
no date, user or host name is written.

The generated package requires scion-sdk>=0.13.0 (`Connector`, `run`,
`load_declaration`, `client_factory` and the pytest conformance plugin).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # the scaffold_* helper modules

from api_surface import SurfaceError  # noqa: E402

SDK_FLOOR = "0.13.0"
SDK_CAP = "0.14"
CORE_CLASS = "Concept"  # a class of the parent ontology (core-foundation)

#: The twenty classes geospatial-v1.ttl declares (MEDULLA-GEOSPATIAL-R001);
#: the same twenty scion_sdk.geospatial.GEOSPATIAL_CLASS_IRIS resolves. The
#: geospatial recipe refuses any other class: the family rolls up onto
#: geospatial-v1 and nothing else.
GEOSPATIAL_CLASSES = frozenset(
    {
        "Aircraft",
        "Vessel",
        "SpaceObject",
        "GroundStation",
        "Camera",
        "Datacenter",
        "Dam",
        "SubmarineCable",
        "Airport",
        "Corridor",
        "Airspace",
        "Fix",
        "Track",
        "Prediction",
        "ForecastCone",
        "CoverageVolume",
        "EarthquakeEvent",
        "WildfireEvent",
        "SpaceLaunchEvent",
        "CycloneAdvisoryEvent",
    }
)
VERBS = (
    ("get", "GET", "readOnlyHint", "Read one {thing} by id."),
    ("create", "POST", "", "Create a {thing}."),
    ("update", "PUT", "idempotentHint", "Replace a {thing} by id."),
    ("delete", "DELETE", "destructiveHint", "Delete a {thing} by id."),
)


def _names(fleet: str) -> dict[str, str]:
    if not re.fullmatch(r"[a-z][a-z0-9]*(-[a-z0-9]+)*", fleet):
        raise SystemExit(f"invalid fleet name {fleet!r}: use lower-case words joined by hyphens")
    short = fleet.removesuffix("-mcp").removesuffix("-api").removesuffix("-agent")
    pkg = fleet.replace("-", "_")
    return {
        "fleet": fleet,
        "pkg": pkg,
        "short": short,
        "upper": short.replace("-", "_").upper(),
        "Display": short.replace("-", " ").title(),
        "Class": short.replace("-", " ").title().replace(" ", ""),
        "spec_id": f"CONN-{fleet.upper()}",
    }


PYPROJECT = """[build-system]
requires = ["setuptools>=84.0.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "{fleet}"
version = "0.1.0"
description = "MCP connector for {Display}."
readme = "README.md"
requires-python = ">=3.12, <3.15"
dependencies = ["scion-sdk[mcp]>={sdk},<{sdk_cap}"]

[project.license]
text = "MIT"

# The SDK serves the declared connector: `{fleet}` starts the server.
[project.scripts]
{fleet} = "scion_sdk.cli:serve"

# The one declared identity: the entry-point name is the fleet name.
[project.entry-points."scion_sdk.connector"]
{fleet} = "{pkg}:connector"

[tool.setuptools.packages.find]
where = ["."]
include = ["{pkg}*"]

[tool.setuptools.package-data]
{pkg} = ["prompts/*.json", "skills/**/*", "ontology/**/*"]
"""

INIT = """\"\"\"MCP connector for {Display}.\"\"\"

from scion_sdk.connector import Connector

from .api_client import Api
from .auth import get_client

connector = Connector(
    api=Api,
    get_client=get_client,
    instructions="Operate {Display}. Read before you change; confirm before you delete.",
)
"""

MAIN = """from scion_sdk import run

if __name__ == "__main__":
    run()
"""

AUTH = """\"\"\"The one place the {Display} client is declared, from SDK components.\"\"\"

from scion_sdk.auth.declare import Bearer, client_factory

from .api_client import Api

# Auth scheme, TLS profile, delegation, retries and credential rotation are SDK
# components. Swap `Bearer` for `ApiKey`, `Basic`, `ClientCredentials`,
# `RefreshToken`, `SessionLogin` or `NoAuth` to match the {Display} API.
_http = client_factory(
    url_env="{upper}_BASE_URL",
    auth=Bearer(env="{upper}_TOKEN"),
    tls="{short}",
    delegation=True,
)


def get_client() -> Api:
    \"\"\"Return the {Display} client over the SDK-governed HTTP client.\"\"\"
    return Api(_http())
"""

API_CLIENT = """\"\"\"The {Display} API operations. The SDK serves one MCP tool per public method.

The HTTP verb in each docstring sets the tool's risk class: GET is read-only,
PUT and POST write, DELETE is destructive and asks the caller to confirm.
\"\"\"

from typing import Any


class Api:
    \"\"\"One method per {Display} API operation.\"\"\"

    def __init__(self, http: Any) -> None:
        self._http = http

    def get_item(self, item_id: str) -> dict[str, Any]:
        \"\"\"GET /items/{{item_id}}: read one item by id.\"\"\"
        return self._http.get(f"/items/{{item_id}}").json()

    def create_item(self, name: str) -> dict[str, Any]:
        \"\"\"POST /items: create an item.\"\"\"
        return self._http.post("/items", json={{"name": name}}).json()

    def update_item(self, item_id: str, name: str) -> dict[str, Any]:
        \"\"\"PUT /items/{{item_id}}: replace an item by id.\"\"\"
        return self._http.put(f"/items/{{item_id}}", json={{"name": name}}).json()

    def delete_item(self, item_id: str) -> dict[str, Any]:
        \"\"\"DELETE /items/{{item_id}}: delete an item by id.\"\"\"
        return self._http.delete(f"/items/{{item_id}}").json()
"""

SOURCES = """\"\"\"Declared data sources: typed data the SDK reads with `load_declaration`.\"\"\"

from scion_sdk.ingest.live_declaration import source_meta

SCHEMA_VERSION = 1

SOURCES = (
    source_meta(
        tool="{short_snake}_get_item",
        source_id="{short_snake}_items",
        record_type="{domain_class}",
        id_field="id",
        ontology_class="{domain_class}",
        fields={{"name": "name"}},
    ),
)
"""

def _agent(kind: str, role: str | None) -> dict:
    """The agent definition every connector prompt carries (connector-surface)."""
    agent: dict = {"kind": kind}
    if role:
        agent["business_role"] = role
    agent.update(
        tools=["{short_snake}_get_item", "{short_snake}_create_item", "{short_snake}_update_item", "{short_snake}_delete_item"],
        skills=["{short}-operations"],
        data={"reads": ["{short_snake}_items"], "writes": ["{short_snake}_items"]},
        guardrails={
            "approval_required": ["{short_snake}_create_item", "{short_snake}_update_item", "{short_snake}_delete_item"],
            "never": ["Change or delete an item the user has not confirmed."],
        },
        outputs=["The item as read or as changed, with its id."],
    )
    return agent


PROMPT = {
    "title": "{Display} operator",
    "description": "Operate the {Display} connector.",
    "identity": {"role": "{Display} operator", "goal": "Use the {Display} tools safely."},
    "metadata": {"topic": "{short}"},
    "prompt_version": "1",
    "serves": "{domain_class}",
    "agent": _agent("operator", None),
}

ROLE_PROMPT = {
    "title": "{Display} item steward",
    "description": "Keep {Display} items correct.",
    "identity": {"role": "{Display} item steward", "goal": "Keep every {Display} item accurate and current."},
    "metadata": {"topic": "{short}"},
    "prompt_version": "1",
    "serves": "{domain_class}",
    "agent": _agent("business-role", "steward"),
}

CONTRACTS = """\"\"\"What the {Display} surface declares: tool use, links, data locations and roles.

The SDK serves these as the `ontology://` contracts resource and answers "how
do I do task X" from them. Every tool is called by a step and named by a link.
\"\"\"

from scion_sdk.surface_contracts import BusinessRole, DataLocation, Refusal, SurfaceLink, ToolStep, ToolUseContract

CONTRACTS = (
    ToolUseContract(
        "read-item",
        (ToolStep("{short_snake}_get_item", params=("item_id",), result=("id", "name"), refusals=(Refusal("NOT_FOUND", "no item has the id"),)),),
    ),
    ToolUseContract(
        "change-item",
        (
            ToolStep("{short_snake}_get_item", params=("item_id",), result=("id", "name")),
            ToolStep("{short_snake}_create_item", params=("name",), result=("id", "name")),
            ToolStep(
                "{short_snake}_update_item",
                params=("item_id", "name"),
                result=("id", "name"),
                refusals=(Refusal("NOT_FOUND", "no item has the id"),),
            ),
        ),
    ),
    ToolUseContract(
        "delete-item",
        (ToolStep("{short_snake}_delete_item", params=("item_id",), result=("id",), refusals=(Refusal("NOT_FOUND", "no item has the id"),)),),
    ),
)
LINKS = (
    SurfaceLink(
        "read-item",
        tools=("{short_snake}_get_item",),
        prompts=("{short}-operator", "{short}-steward"),
        skills=("{short}-operations",),
    ),
    SurfaceLink(
        "change-item",
        tools=("{short_snake}_get_item", "{short_snake}_create_item", "{short_snake}_update_item"),
        prompts=("{short}-operator", "{short}-steward"),
        skills=("{short}-operations",),
    ),
    SurfaceLink(
        "delete-item",
        tools=("{short_snake}_delete_item",),
        prompts=("{short}-operator", "{short}-steward"),
        skills=("{short}-operations",),
    ),
)
LOCATIONS = (DataLocation("{short_snake}_items", ("{domain_class}",), "{upper}_BASE_URL", "{short_snake}_get_item", federation_key="id"),)
ROLES = (BusinessRole("steward", tasks=("read-item", "change-item", "delete-item")),)
"""

SKILL = """---
name: {short}-operations
skill_type: skill
domain: connector
description: Operate {Display} through its MCP tools. Use when reading or changing {Display} items.
---

# {Display} operations

1. Read the item with `{short_snake}_get_item`.
2. Change it with `{short_snake}_create_item` or `{short_snake}_update_item`.
3. Delete with `{short_snake}_delete_item` only after the user confirms.
"""

DEVELOPMENT_SKILL = """---
name: {fleet}-development
skill_type: skill
domain: development
description: >-
  Develop, test, gate, and release the {fleet} connector. Use when changing
  its API mappings, MCP tools, packaging, documentation, or repository gates.
license: MIT
tags: [{fleet}, development, connector, test, gates]
tier: repository
metadata:
  author: Knuckles-Team
  version: '0.1.0'
---

# {fleet} development

This repository owns the {Display} transport, mappings, MCP tools and package
content. Shared connector contracts, authentication and transports belong to
`scion-sdk`; admission, serving and durable graph state belong to
their owning repositories. Keep provider credentials, endpoints and raw data
out of source, logs and skill content.

## Delivery contract

Specs are designed before implementation. A row is delivered when its behaviour is
fully implemented, wired to its production entry point, passes every test level
its test-spec names, is bound to its tests, and is verified by the gates. There
is no time limit. Cite the owning spec row in the commit trailer.

- Find the owning row first with `git grep -n "<term>" -- specs` and extend that
  spec before adding new requirement text.
- Reuse existing SDK clients, transport policies and tool factories. Do not
  create a second implementation of a connector capability.
- Keep changes scoped to this connector. A change owned by the SDK, Arbora or
  the knowledge graph belongs in that repository instead.
- Every delivered requirement needs a bound test. Spec status is computed by
  `pipelines-hook spec-status` at read time; `status.json` is never committed.
- One logical change per commit, with `Spec: <ID>` and the assisting agent
  trailer adjacent in the final paragraph.

## Setup and gates

On the first checkout, create the lockfile before using locked commands:

```bash
uv lock
uv sync --locked
```

Run the repository gate from the checkout root:

```bash
uvx pre-commit run --all-files
```

For focused feedback, run the relevant tests with the repository's pinned
environment. The canonical `.pre-commit-config.yaml` delegates
`connector-standard`, `secrets`, `spec`, `tests-fast` and
`dependency-readiness` to `Knuckles-Team/pipelines` at `rev: main`; do not
replace those shared hooks with local copies or bypass a failing check.
The generated starter test is `tests/test_api_client.py::test_each_operation_calls_its_endpoint`;
keep that path and test name in sync when changing the starter operations.

## Connector-specific checks

- Keep the MCP surface aligned with `scion-sdk`.
- Validate environment and TLS settings before provider calls.
- Mock external provider calls in tests; never use live credentials in a local gate.
- Keep `{pkg}/skills/` package data intact when adding skills.
- Documentation lives under `pages/` and is published by the shared Pages
  workflow; source status records live under `specs/`.
- The scaffold leaves `shared_theme_enabled: false` because the shared Pages
  workflow requires canonical theme outputs in the content tree. If this
  connector adopts the shared theme, use the pinned pipelines checkout and its
  `scripts/sync_mkdocs_theme.py sync` command to generate the assets, review
  them, commit them, and only then enable the caller flag. Never hand-copy or
  reimplement the provider assets.

## Delivery discipline

Work in a real Git worktree based on `origin/main`. Inspect the complete diff,
stage only reviewed paths and verify `git status --short` after every gate. Do
not use `git stash`, `git add -A` or `git add .`; do not claim Pages publication
until a successful exact-source workflow run and the public page are both
observed.
"""

ONTOLOGY = """@prefix : <https://knuckles-team.github.io/ontology/connector/{short}#> .
@prefix core: <https://knuckles-team.github.io/ontology/core#> .
@prefix kg: <http://knuckles.team/kg#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# {Display} classes. Every class extends a core class of the parent ontology
# through rdfs:subClassOf. The pack never imports the parent ontology. Each root
# class names the parent catalog of an engine that serves the organization base
# (core:) and of one that still serves the shared kg: namespace, so onboarding
# does not refuse the pack as ONTOLOGY_ORPHAN on either engine.

:{Class}Item a owl:Class ;
    rdfs:subClassOf core:{core}, kg:{core} ;
    rdfs:label "{Display} Item" ;
    rdfs:comment "An item served by the {Display} API." .

:{short_camel}RelatedTo a owl:ObjectProperty ;
    rdfs:label "{Display} related to" ;
    rdfs:comment "Links a {Display} item to any core concept it describes." ;
    rdfs:domain :{Class}Item ;
    rdfs:range core:{core} .
"""

# The geospatial recipe swaps the sample ontology for this one: the package
# holds its own sync-lifecycle bookkeeping only and never redeclares a
# geospatial domain class — the stream rolls up onto medulla's geospatial-v1
# module through its `ontology_class` hint (US-CONNECTOR-BUILDER-R016.2).
GEOSPATIAL_ONTOLOGY = """@prefix : <https://knuckles-team.github.io/ontology/connector/{short}#> .
@prefix core: <https://knuckles-team.github.io/ontology/core#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

# {fleet} ontology — this connector's OWN admin/lifecycle record.
# It does NOT redeclare the geospatial domain classes: the {Display} stream
# maps onto medulla's geospatial-v1 :{domain_class} (geospatial-v1.ttl,
# MEDULLA-GEOSPATIAL-R001) through `{pkg}/connector_sources`'s
# `ontology_class` hint — never by duplicating the class here. See the
# binding contracts: medulla
# specs/geospatial-world-model/contracts/connector-geospatial-mapping.md
# and scion-sdk specs/scion-source-ingest/contracts/geospatial-live-feed.md.

:{Class}SyncRun a owl:Class ;
    rdfs:subClassOf core:Event ;
    rdfs:label "{Display} Sync Run" ;
    rdfs:comment "One bounded sweep of the {Display} feed: a durable record of the ask and its checkpoint, not the ingested data itself." .

:syncsStream a owl:ObjectProperty ;
    rdfs:label "syncs stream" ;
    rdfs:comment "Links a {Display} SyncRun to the feed it swept." ;
    rdfs:domain :{Class}SyncRun ;
    rdfs:range core:{core} .
"""

README = """# {fleet}

MCP connector for {Display}. The SDK serves everything over MCP: tools, prompts,
skills, ontology resources and the data-source declaration (`connector://resources`).

    pip install {fleet}
    {fleet} --transport stdio

Settings: `{upper}_BASE_URL`, `{upper}_TOKEN`.
"""

AGENTS = """# {fleet}

## Spec-driven development

Every feature starts with a spec, in this order. Read `.specify/memory/constitution.md` first; it inherits the [organization constitution](https://github.com/Knuckles-Team/pipelines/blob/main/.specify/memory/constitution.md). Route the feature with the [ecosystem boundaries](https://github.com/Knuckles-Team/pipelines/blob/main/reference/ecosystem-boundaries.md) and file each part in its owner's `specs/`. Run the flow with the skills in the table (universal-skills). Rules: [spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md); templates: `.specify/templates/`, vended by pipelines.

| Step | Skill | Writes | Checked by |
|---|---|---|---|
| Constitution | `speckit-constitution` | `.specify/memory/constitution.md` | spec-standard constitution check |
| Specify | `speckit-specify` | `specs/<id>/spec.md`, `requirements.md` | spec-standard |
| Clarify | `speckit-clarify` | resolves each `[NEEDS CLARIFICATION: ...]` marker | spec-standard clarification check |
| Plan | `speckit-plan` | `plan.md` (upstream sections, Build contract, Production caller chain, Cross-repo seams) | spec-standard plan check |
| Tasks | `speckit-tasks` | `tasks.md`: `- [ ] T001 [P] [US1] <ROW-ID> ...` | spec-standard task-line check |
| Analyze | `speckit-analyze`, `speckit-checklist` | `checklists/requirements.md`, gap fixes | spec-standard analysis and checklist |
| Implement | `speckit-implement` | code and bound tests (`mark.spec("ID")` or `// spec: ID`) | `pipelines-hook spec-trailers` |
| Land | repository development skill | commit with `Spec: <IDs>` directly above `Co-Authored-By` | `spec-status` computes SPECIFIED, LANDED, VERIFIED, RETIRED |
| Release | repository development skill | pipelines `releases/*.yml` bundles (the PIPE-RELEASE bundle rows) | `release-standard` |

Never write code for a row that is not SPECIFIED in this repository's `specs/`. If no row owns the behavior, extend the owning spec first. Never write `status.json` or a `Status:` line; the state is computed.

## Connector

{Display} connector. The operations are the methods of `{pkg}/api_client.py`; the SDK
serves one tool per method. `{pkg}/auth.py` builds the client, `{pkg}/connector_sources.py`
declares the data sources. Everything else is an SDK component or a shared pipelines file.

## Release

Bump first, tag last. A tag whose commit still carries the previous version rebuilds the
old version under the new tag and PyPI refuses it; the shared `python_pipeline.yml` guard
fails when the tag differs from the package version or the version is already on PyPI.

1. Bump the version first: it lives in `pyproject.toml` (and `.bumpversion.cfg` when the
   repo has one; then use `bump2version --config-file .bumpversion.cfg --allow-dirty --no-commit --no-tag <part>`).
   Refresh the lock and any recorded fixture that embeds the version in the same PR.
2. Merge the bump PR.
3. At the merged commit, check `git show <commit>:pyproject.toml` carries the intended
   version and that it is unpublished:
   `curl -s -o /dev/null -w '%{{http_code}}' https://pypi.org/pypi/{fleet}/X.Y.Z/json` must print `404`.
4. Only then push the tag `vX.Y.Z` on that commit.
5. Confirm the wheel and sdist are on PyPI.
6. Tag on the wrong commit and nothing published: delete the tag and re-tag. Anything
   published: cut the next patch; never move a published tag.
"""

# The reference pre-commit configuration of pipelines (templates/connector/pre-commit-config.yaml).
PRECOMMIT = """default_install_hook_types: [pre-commit, pre-push]
default_stages: [pre-commit]
repos:
- repo: https://github.com/pre-commit/pre-commit-hooks
  rev: 3e8a8703264a2f4a69428a0aa4dcb512790b2c8c # v6.0.0
  hooks:
  - id: trailing-whitespace
  - id: end-of-file-fixer
  - id: check-merge-conflict
  - id: check-yaml
    args: [--unsafe]
  - id: check-toml
  - id: check-json
  - id: detect-private-key
- repo: https://github.com/astral-sh/ruff-pre-commit
  rev: cb8c523fd4835aba42af70f4cad5568db4df0b6c # v0.16.0
  hooks:
  - id: ruff-check
  - id: ruff-format
- repo: https://github.com/Knuckles-Team/pipelines
  rev: main
  hooks:
  - id: connector-standard
  - id: secrets
  - id: spec
    stages: [pre-push]
  - id: tests-fast
    stages: [pre-push]
  - id: dependency-readiness
"""

PIPELINE = """name: Build|Upload|Release Python Package

on:
  push:
    branches:
      - 'main'

permissions:
  contents: read

jobs:
  publish-pypi:
    uses: Knuckles-Team/pipelines/.github/workflows/python_pipeline.yml@main
    with:
      connector: true
    permissions:
      contents: write
    secrets:
      PYPI_API_TOKEN: ${{{{ secrets.PYPI_API_TOKEN }}}}
  publish-docker:
    needs: publish-pypi
    uses: Knuckles-Team/pipelines/.github/workflows/container_pipeline.yml@main
    with:
      render_connector: true
    permissions:
      contents: read
    secrets:
      DOCKER_REGISTRY: ${{{{ secrets.DOCKER_REGISTRY }}}}
      DOCKER_USERNAME: ${{{{ secrets.DOCKER_USERNAME }}}}
      DOCKER_PASSWORD: ${{{{ secrets.DOCKER_PASSWORD }}}}
      DOCKER_REPOSITORY: ${{{{ secrets.DOCKER_REPOSITORY }}}}
"""

CONNECTOR_PR = """name: Connector PR

on: pull_request

concurrency:
  group: pr-${{{{ github.workflow }}}}-${{{{ github.event.pull_request.number }}}}
  cancel-in-progress: true

permissions:
  contents: read

jobs:
  gates:
    uses: Knuckles-Team/pipelines/.github/workflows/connector_pr_pipeline.yml@main
"""

SPEC_DASHBOARD = """{{
  "version": 1,
  "sources": [
    {{
      "glob": "specs/*/status.json",
      "kind": "spec"
    }}
  ]
}}
"""

PAGES = """name: Deploy GitHub Pages

on:
  push:
    branches:
      - main
    paths:
      - 'pages/**'
      - 'specs/**'
      - '.github/spec-dashboard.json'
      - '.github/workflows/pages.yml'
  workflow_dispatch: {{}}

permissions:
  contents: read

jobs:
  publish-pages:
    uses: Knuckles-Team/pipelines/.github/workflows/pages_pipeline.yml@main
    with:
      content_source: pages
      # Canonical theme assets are not scaffolded. Opt in only after running
      # pipelines/scripts/sync_mkdocs_theme.py sync from a pinned checkout.
      shared_theme_enabled: false
      spec_dashboard_enabled: true
      spec_dashboard_config: .github/spec-dashboard.json
    permissions:
      contents: read
      pages: write
      id-token: write
"""

PAGES_INDEX = """# {fleet}

MCP connector for {Display}. The shared Pages workflow publishes this source
tree and the spec-delivery dashboard.
"""

TEST = """\"\"\"Tests of the {Display} client logic. SDK behavior is tested by the SDK plugin.\"\"\"

from unittest.mock import MagicMock

from {pkg}.api_client import Api


def test_each_operation_calls_its_endpoint():
    http = MagicMock()
    api = Api(http)
    api.get_item("1")
    api.create_item("a")
    api.update_item("1", "b")
    api.delete_item("1")
    http.get.assert_called_once_with("/items/1")
    http.post.assert_called_once_with("/items", json={{"name": "a"}})
    http.put.assert_called_once_with("/items/1", json={{"name": "b"}})
    http.delete.assert_called_once_with("/items/1")
"""

SPEC_FILES = {
    "spec.md": """# {spec_id} — {Display} connector

Owner: {fleet}.

## Outcome

The {Display} connector serves one MCP tool per {Display} API operation.

## Scope

In scope: the operations, source mappings, prompts, skills and ontology of {Display}.
Out of scope: server start, tests of SDK behavior, version files, container files and gates (the SDK and pipelines own them).

## Why a new spec

No spec in this repository owns the {Display} operations.
""",
    "plan.md": """# {spec_id} — Plan

## Architecture

`{pkg}/api_client.py` holds one method per operation. `{pkg}/auth.py` builds the client. The SDK `Connector` and `run` entry serve one tool per method.

## Interfaces

Entry point `scion_sdk.connector`: `{fleet} = "{pkg}:connector"`.
""",
    "requirements.md": """# {spec_id} — Requirements

| ID | Requirement | Acceptance |
|---|---|---|
| `{spec_id}-R001` | **One tool per operation.** The connector must register each {Display} API operation as its own tool. | `tests/test_api_client.py::test_each_operation_calls_its_endpoint` |
""",
    "tasks.md": """# {spec_id} — Tasks

- [ ] **{spec_id}-R001:** One tool per operation.
""",
    "test-spec.md": """# {spec_id} — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `{spec_id}-R001` | `tests/test_api_client.py::test_each_operation_calls_its_endpoint` |
""",
}


CONSTITUTION = """# {Display} connector constitution

This connector inherits the [organization constitution](https://github.com/Knuckles-Team/pipelines/blob/main/.specify/memory/constitution.md) version 1.0.0. Every article of that constitution applies here. This file adds only the rules of this connector.

**Inherits**: organization constitution v1.0.0 | **Version**: 1.0.0 | **Ratified**: [date] | **Last amended**: [date]

## Organization standards

- [Spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md): one owning spec per capability, computed states, `Spec:` trailers.
- [Ecosystem boundaries](https://github.com/Knuckles-Team/pipelines/blob/main/reference/ecosystem-boundaries.md): which repository owns which requirement.
- [Wording standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/ste.md): sentences of 20 words or fewer, with `must`, `should`, or `may`.

## Repository articles

### R-I. One external system

This connector wraps {Display} and nothing else. Shared helpers, domain maths and stores belong to their owners.

**Enforced by:** `connector-surface-audit` and `sdk-conformance` in pipelines.

**Plan check:** Does the change touch only the calls, mappings and tools of {Display}?

### R-II. One tool per API operation

Each API operation is one public method of `Api` and one served tool. No tool condenses operations behind an action or parameter dispatch.

**Enforced by:** `scripts/check_tool_parity.py` in the `connector-builder` skill and `connector-surface-audit`.

**Plan check:** Does every new operation add exactly one method and one tool?

### R-III. The SDK is the only dependency

The connector depends on the connector SDK alone. Auth, TLS, paging, limits and optional dependencies come from SDK components and extras.

**Enforced by:** `sdk-conformance`, `connector-graphql` and `connector-standard` in pipelines.

**Plan check:** Does the change add no direct dependency and no copy of an SDK capability?

## Repository limits

This connector sets no numeric limit of its own. It follows the organization limits table.

Amend this file in a reviewed change. State the impact in the pull request. When the organization constitution changes its version, update the **Inherits** line in the same change.
"""


CLAUDE_MD = """# CLAUDE.md

The canonical agent guidance lives in `AGENTS.md`, imported below. Edit `AGENTS.md`, never this file.

@AGENTS.md
"""


def _wrap_files(n: dict[str, str], upstream: str, scope_args: tuple[str, ...]) -> dict[str, str]:
    """The files of a connector that wraps an existing MCP server (US-CONNECTOR-BUILDER-R012)."""
    import scaffold_wrap as w

    pkg = n["pkg"]
    if upstream.startswith(("http://", "https://")):
        transport, kind = w.HTTP_TRANSPORT, "http"
    else:
        transport, kind = w.STDIO_TRANSPORT.format(command=upstream, upper=n["upper"]), "stdio"
    fields = {**n, "kind": kind, "transport": transport, "scope_args": "(" + ", ".join(f'"{a}"' for a in scope_args) + ("," if len(scope_args) == 1 else "") + ")"}
    files = {
        f"{pkg}/__init__.py": w.INIT,
        f"{pkg}/upstreams.py": w.UPSTREAMS,
        f"{pkg}/governance.py": w.GOVERNANCE,
        f"{pkg}/probe.py": w.PROBE,
        f"{pkg}/connector_sources.py": w.SOURCES,
        f"{pkg}/skills/{n['short']}-operations/SKILL.md": w.SKILL,
        f"{pkg}/ontology/{n['short']}.ttl": w.ONTOLOGY,
        "tests/test_governance.py": w.TEST_GOVERNANCE,
        "tests/test_coverage.py": w.TEST_COVERAGE,
        "tests/test_upstreams.py": w.TEST_UPSTREAMS,
    }
    out = {}
    for path, text in files.items():
        # The upstream transport is pre-formatted; format it into the module once.
        if path.endswith("upstreams.py") and "tests/" not in path:
            text = text.replace("{transport}", transport)
        out[path] = text.format(**fields) if "{" in text else text
    return out


def _wrap_spec(n: dict[str, str]) -> dict[str, str]:
    import scaffold_wrap as w

    sid = n["spec_id"]
    rows = [(f"{sid}-{rid}", title, text.format(**n), test) for rid, title, text, test in w.SPEC_ROWS]
    req = [f"# {sid} — Requirements\n", "| ID | Requirement | Acceptance |", "|---|---|---|"]
    req += [f"| `{i}` | **{t}.** {x} | `{v}` |" for i, t, x, v in rows]
    tasks = [f"# {sid} — Tasks\n"] + [f"- [ ] **{i}:** {t}." for i, t, _, _ in rows]
    tspec = [f"# {sid} — Test specification\n", "| Test ID | Requirement | Proving test |", "|---|---|---|"]
    tspec += [f"| T-{k:03d} | `{i}` | `{v}` |" for k, (i, _, _, v) in enumerate(rows, 1)]
    return {
        "requirements.md": "\n".join(req) + "\n",
        "tasks.md": "\n".join(tasks) + "\n",
        "test-spec.md": "\n".join(tspec) + "\n",
        "plan.md": (
            f"# {sid} — Plan\n\n## Architecture\n\n`{n['pkg']}/upstreams.py` declares the provider MCP server. "
            "The SDK upstream registry mounts it under the connector namespace with the provider's typed schemas. "
            f"`{n['pkg']}/governance.py` adds approval, scope, refusal codes and audit on every call.\n\n"
            f"## Interfaces\n\nEntry point `scion_sdk.connector`: `{n['fleet']} = \"{n['pkg']}:connector\"`. "
            f"Settings: `{n['upper']}_UPSTREAM_URL`, `{n['upper']}_TOKEN`, `{n['upper']}_ALLOWED_SCOPES`, "
            f"`{n['upper']}_UPSTREAM_FINGERPRINT`.\n"
        ),
    }


def _apply_surface(n: dict[str, str], out: dict[str, str], operations: list, source: str) -> None:
    """Replace the sample operations with the extracted ones in every file that names them (R015.4)."""
    import scaffold_surface

    rendered = scaffold_surface.render(n, operations, source)
    agent = rendered.pop("agent")
    out.update(rendered)
    for name in ("operator", "steward"):
        key = f"{n['pkg']}/prompts/{n['short']}-{name}.json"
        doc = json.loads(out[key])
        doc["agent"].update(tools=agent["tools"], data=agent["data"])
        doc["agent"]["guardrails"].update(approval_required=agent["approval_required"], never=agent["never"])
        out[key] = json.dumps(doc, indent=2) + "\n"


def _proxy_files(n: dict[str, str], out: dict[str, str]) -> None:
    """The optional first-party upstream: declared only while its switch is on (R015.5)."""
    import scaffold_proxy

    pkg = n["pkg"]
    out[f"{pkg}/upstreams.py"] = scaffold_proxy.UPSTREAMS.format(**n)
    out[f"{pkg}/__init__.py"] = scaffold_proxy.connector_init(out[f"{pkg}/__init__.py"])
    out["README.md"] = out["README.md"].replace(
        f"Settings: `{n['upper']}_BASE_URL`, `{n['upper']}_TOKEN`.",
        f"Settings: `{n['upper']}_BASE_URL`, `{n['upper']}_TOKEN`. The provider's own MCP server is off by default; "
        f"set `{n['upper']}_UPSTREAM_PROXY=true` and `{n['upper']}_UPSTREAM_URL` to serve it beside the API tools.",
    )


def tree(
    fleet: str,
    wrap_mcp: str | None = None,
    surface: Path | None = None,
    scope_args: tuple[str, ...] = (),
    upstream_proxy: bool = False,
    geospatial: str | None = None,
) -> dict[str, str]:
    """Return every generated file as relative path -> text."""
    if geospatial is not None and geospatial not in GEOSPATIAL_CLASSES:
        raise SurfaceError(
            f"--geospatial must name one of the geospatial-v1 classes; {geospatial!r} is not declared "
            "(the family rolls up onto medulla's geospatial-v1 module and nothing else)"
        )
    n = _names(fleet)
    n.update(sdk=SDK_FLOOR, sdk_cap=SDK_CAP, core=CORE_CLASS, short_snake=n["short"].replace("-", "_"), short_camel=n["Class"][0].lower() + n["Class"][1:])
    # The mapped class every stream declaration names: the geospatial-v1 class
    # under the recipe, the sample item class in the default mode (R016.4).
    n["domain_class"] = geospatial or f"{n['Class']}Item"
    pkg, spec = n["pkg"], f"specs/{fleet}"

    def fmt(text: str) -> str:
        return text.format(**n)

    def render_prompt(doc: dict) -> str:
        return re.sub(r"\{(\w+)\}", lambda m: n.get(m.group(1), m.group(0)), json.dumps(doc, indent=2))

    prompt = render_prompt(PROMPT)
    files = {
        "pyproject.toml": PYPROJECT,
        "README.md": README,
        "AGENTS.md": AGENTS,
        "CLAUDE.md": CLAUDE_MD,
        ".pre-commit-config.yaml": PRECOMMIT,
        ".github/spec-dashboard.json": SPEC_DASHBOARD,
        ".github/workflows/pipeline.yml": PIPELINE,
        ".github/workflows/connector-pr.yml": CONNECTOR_PR,
        ".github/workflows/pages.yml": PAGES,
        "pages/index.md": PAGES_INDEX,
        f"{pkg}/__init__.py": INIT,
        f"{pkg}/__main__.py": MAIN,
        f"{pkg}/api_client.py": API_CLIENT,
        f"{pkg}/auth.py": AUTH,
        f"{pkg}/connector_sources.py": SOURCES,
        f"{pkg}/connector_contracts.py": CONTRACTS,
        f"{pkg}/skills/{n['short']}-operations/SKILL.md": SKILL,
        f"{pkg}/skills/{fleet}-development/SKILL.md": DEVELOPMENT_SKILL,
        f"{pkg}/ontology/{n['short']}.ttl": GEOSPATIAL_ONTOLOGY if geospatial else ONTOLOGY,
        "tests/test_api_client.py": TEST,
        ".specify/memory/constitution.md": CONSTITUTION,
        "specs/README.md": "# Specifications\n\n- [`{spec_id}`]({fleet}/spec.md) — {Display} connector tools.\n",
    }
    out = {path: fmt(text) for path, text in files.items()}
    out[f"{pkg}/prompts/{n['short']}-operator.json"] = prompt + "\n"
    out[f"{pkg}/prompts/{n['short']}-steward.json"] = render_prompt(ROLE_PROMPT) + "\n"
    for name, text in SPEC_FILES.items():
        out[f"{spec}/{name}"] = fmt(text)
    out[".gitignore"] = "# Spec status is computed at read time, never committed.\nspecs/*/status.json\n"
    if geospatial:
        out[f"{spec}/plan.md"] += (
            f"\n## Geospatial mapping\n\nThe stream rolls up onto medulla's geospatial-v1 `:{geospatial}` "
            f"through the `ontology_class` hint in `{pkg}/connector_sources.py`; the package ontology holds "
            f"only this connector's sync-lifecycle bookkeeping and never redeclares a domain class. Binding "
            f"contracts: medulla `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md` "
            f"and scion-sdk `specs/scion-source-ingest/contracts/geospatial-live-feed.md`.\n"
        )
    if wrap_mcp:
        import scaffold_wrap as w

        for gone in (f"{pkg}/api_client.py", f"{pkg}/auth.py", "tests/test_api_client.py"):
            out.pop(gone)
        out.update(_wrap_files(n, wrap_mcp, scope_args))
        for name, text in _wrap_spec(n).items():
            out[f"{spec}/{name}"] = text
        out["pyproject.toml"] = out["pyproject.toml"].replace(
            '[project.entry-points', f'{fleet}-probe = "{pkg}.probe:main"\n\n[project.entry-points', 1
        )
        out["README.md"] = out["README.md"].replace(
            f"Settings: `{n['upper']}_BASE_URL`, `{n['upper']}_TOKEN`.",
            f"Wraps the provider's MCP server. Settings: `{n['upper']}_UPSTREAM_URL`, `{n['upper']}_TOKEN`, "
            f"`{n['upper']}_ALLOWED_SCOPES`.",
        )
        out[f"{pkg}/connector_contracts.py"] = fmt(w.CONTRACTS)
        for name in ("operator", "steward"):
            key = f"{pkg}/prompts/{n['short']}-{name}.json"
            doc = json.loads(out[key])
            agent = doc["agent"]
            agent["tools"] = ["connector_refusal_codes", "registry_list_namespaces", "registry_status", "registry_activate", "registry_deactivate"]
            agent["data"] = {"reads": [f"{n['short_snake']}_upstream"], "writes": []}
            agent["guardrails"]["approval_required"] = ["registry_activate", "registry_deactivate"]
            doc["serves"] = f"{n['Class']}Operation"
            out[key] = json.dumps(doc, indent=2) + "\n"
        out[f"{pkg}/prompts/{n['short']}-operator.json"] = out[f"{pkg}/prompts/{n['short']}-operator.json"].replace(
            f"{n['Class']}Item", f"{n['Class']}Operation"
        )
    if surface:
        import api_surface

        source = Path(surface)
        _apply_surface(n, out, api_surface.load_surface(source), source.name)
        out[f"{spec}/plan.md"] += (
            f"\n## Operations source\n\nThe operations come from `{source.name}`, extracted with the connector-builder "
            "`api_surface.py`: one `Api` method and one served tool per operation. The generated methods are reviewed "
            "source, not a build artifact.\n"
        )
    import scaffold_complete

    for key in [k for k in out if k.startswith(f"{pkg}/prompts/")]:
        doc = json.loads(out[key])
        agent = doc.pop("agent")
        directive = scaffold_complete.agent_directive(doc["identity"]["role"], doc["identity"]["goal"], agent)
        out[key] = json.dumps({**doc, "instructions": {"core_directive": directive}, "agent": agent}, indent=2) + "\n"
    if upstream_proxy:
        if wrap_mcp:
            raise SystemExit("--upstream-proxy adds an optional upstream to an API connector; --wrap-mcp already wraps one")
        _proxy_files(n, out)
    return dict(sorted(out.items()))


def project(
    fleet: str,
    wrap_mcp: str | None = None,
    surface: Path | None = None,
    scope_args: tuple[str, ...] = (),
    profile: Path | None = None,
    upstream_proxy: bool = False,
    geospatial: str | None = None,
) -> dict[str, str]:
    """The whole project: the repository under `<fleet>/` and the deployment bundle (R013)."""
    import scaffold_deploy

    out = {f"{fleet}/{rel}": text for rel, text in tree(fleet, wrap_mcp, surface, scope_args, upstream_proxy, geospatial).items()}
    upstream_url = wrap_mcp if wrap_mcp and wrap_mcp.startswith(("http://", "https://")) else None
    out.update(scaffold_deploy.bundle(_names(fleet), scaffold_deploy.load_profile(profile), upstream_url))
    return dict(sorted(out.items()))


def scaffold(
    fleet: str,
    output_dir: Path,
    wrap_mcp: str | None = None,
    surface: Path | None = None,
    scope_args: tuple[str, ...] = (),
    profile: Path | None = None,
    upstream_proxy: bool = False,
    geospatial: str | None = None,
) -> list[Path]:
    """Write the project under `output_dir`; never overwrite an existing file."""
    written: list[Path] = []
    for rel, text in project(fleet, wrap_mcp, surface, scope_args, profile, upstream_proxy, geospatial).items():
        path = output_dir / rel
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        written.append(path)
    return written


def complete(repo: Path, *, use_sdk: bool = True) -> list[str]:
    """Add every missing surface file to the existing connector at `repo` (US-CONNECTOR-BUILDER-R011.17)."""
    import scaffold_complete

    return scaffold_complete.complete(repo, {"core": CORE_CLASS, "ontology": ONTOLOGY}, use_sdk=use_sdk)


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] in (["complete"], ["upgrade"]):
        mode = argparse.ArgumentParser(prog="scaffold_connector.py complete", description="Complete an existing connector.")
        mode.add_argument("repo", type=Path, help="path of the existing connector repository")
        mode.add_argument("--static", action="store_true", help="derive contracts from the Api methods only")
        args = mode.parse_args(argv[1:])
        report = complete(args.repo, use_sdk=not args.static)
        print("\n".join(report) if report else "complete: nothing to add")
        return 0
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("fleet_name", help="fleet name, for example example-mcp")
    parser.add_argument("--output-dir", type=Path, default=Path.cwd())
    parser.add_argument("--wrap-mcp", metavar="URL_OR_COMMAND", help="wrap an existing MCP server (http URL or stdio command)")
    parser.add_argument("--openapi", metavar="SPEC", type=Path, help="OpenAPI 3 document (JSON or YAML) the operations are extracted from")
    parser.add_argument("--spec-surface", metavar="LIST", type=Path, help="recorded operation list (JSON) the operations come from")
    parser.add_argument("--upstream-proxy", action="store_true", help="add the optional provider MCP server, off until its setting is on")
    parser.add_argument(
        "--geospatial",
        metavar="CLASS",
        help="geospatial recipe: one of the geospatial-v1 classes the stream rolls up onto (US-CONNECTOR-BUILDER-R016)",
    )
    parser.add_argument("--scope-arg", action="append", default=[], help="argument name checked against the scope allow list")
    parser.add_argument("--deploy-profile", type=Path, help="YAML site values for the deployment bundle")
    args = parser.parse_args(argv)
    if args.wrap_mcp and (args.openapi or args.spec_surface):
        parser.error("--wrap-mcp and --openapi/--spec-surface are exclusive")
    if args.openapi and args.spec_surface:
        parser.error("--openapi and --spec-surface are exclusive")
    if args.geospatial and (args.wrap_mcp or args.openapi or args.spec_surface):
        parser.error("--geospatial is exclusive with --wrap-mcp, --openapi and --spec-surface")
    try:
        written = scaffold(
            args.fleet_name, args.output_dir, args.wrap_mcp, args.openapi or args.spec_surface,
            tuple(args.scope_arg), args.deploy_profile, args.upstream_proxy, args.geospatial,
        )
    except SurfaceError as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2
    print(f"{args.fleet_name}: wrote {len(written)} files under {args.output_dir}")
    print(f"  repository: {args.fleet_name}/  images/{args.fleet_name}/  services/{args.fleet_name}/k8s/  onboarding/{args.fleet_name}/")
    print("Before the first push run: pipelines-hook connector-name --strict")
    print("  and: pipelines-hook connector-ontology-map graph-check (see SKILL.md)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
