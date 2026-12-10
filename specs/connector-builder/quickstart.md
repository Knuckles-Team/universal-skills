# US-CONNECTOR-BUILDER quickstart

Run the proofs from the repository root.

## Scaffold tests

```bash
uv run pytest tests/test_connector_builder_connector_scaffold.py
```

Expected: the generated tree, determinism, workflow, ontology, gate and conformance tests pass.

## Generate a connector by hand

```bash
python3 universal_skills/skills/connector-builder/scripts/scaffold_connector.py example-mcp --output-dir "$(mktemp -d)"
```

Expected: the script prints the number of files written and the two gate commands to run before the first push.

## Generate a connector from an OpenAPI document

```bash
python3 universal_skills/skills/connector-builder/scripts/scaffold_connector.py example-mcp --openapi openapi.json --output-dir "$(mktemp -d)"
uv run pytest tests/test_connector_builder_api_surface.py
```

Expected: the `Api` class holds one method per operation. Add `--upstream-proxy` to declare the provider MCP server as an optional upstream; it stays off until `EXAMPLE_UPSTREAM_PROXY` is true.
