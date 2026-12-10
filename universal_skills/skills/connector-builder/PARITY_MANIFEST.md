# Connector Builder parity contract

`scripts/scaffold_connector.py` writes a portable connector repository holding only
connector-specific files. Project-owned files stay unchanged on rerun.

| Artifact | Owner and contract |
|---|---|
| `pyproject.toml` | Connector. The only place the version, the fleet name entry point and the SDK floor are spelled. |
| `<pkg>/__init__.py`, `__main__.py` | Connector. The `Connector` value and the two-line `run()` entry. |
| `<pkg>/api_client.py`, `auth.py` | Connector. One method per operation; one `client_factory` declaration. |
| `<pkg>/connector_sources.py` | Connector. Declared data sources as data. |
| `<pkg>/prompts/`, `skills/`, `ontology/` | Connector content, served by convention over MCP. |
| `.specify/memory/constitution.md` | Connector. Inherits the pipelines organization constitution and adds the connector articles. |
| `specs/`, `README.md`, `AGENTS.md`, `tests/` | Connector. Specs follow the pipelines spec standard. |
| `.pre-commit-config.yaml` | Pipelines hook reference, including the aggregate connector gate, copied from the shared connector template. Hook implementations and policy remain in pipelines. |
| `.github/spec-dashboard.json`, `docs/index.md` | Connector-owned dashboard source and minimal source page. The Pages job and dashboard renderer remain in the pipelines connector pipeline, which publishes on a `v*` tag. |
| `.github/workflows/connector.yml` | The one pipelines CI caller, a byte copy of `templates/workflows/connector.yml`. The jobs themselves remain in pipelines. |
| `pytest.ini`, `LICENSE`, the `test` extra of `pyproject.toml` | Connector. The test configuration CI needs to spawn pytest, and the MIT licence text. |
| `<pkg>/skills/<fleet>-development/SKILL.md` | Connector-owned repository development contract: delivery contract, setup/gates, connector checks and delivery discipline. |
| Server, health route, transports, version lookup, conformance tests | SDK. |
| Version bump, `docker/*`, shapes, attestation, sanitizer, codespell list | Pipelines, rendered or generated at build or release. |
