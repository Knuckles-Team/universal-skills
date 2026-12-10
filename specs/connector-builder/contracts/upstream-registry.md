# Contract — upstream-registry

Provider: scion-sdk SCION-CONNECTOR-CONTROL-R914
Consumer: universal-skills US-CONNECTOR-BUILDER-R015.5

## Wire shape

A connector passes `UpstreamDecl` values to `Connector(upstreams=...)`. Each value holds a namespace, a transport kind, a URL or a command, a credential reference, an optional TLS profile and an optional drift fingerprint. The SDK mounts the upstream tools as `<namespace>_<tool>`, owns the routing, the pool, the health check and the drift check, and serves the registry tools. The scaffold writes the declaration as data and never routes a call.

## Refusal codes

The SDK refuses a declaration with one code of its closed set, for example `UPSTREAM_DECL_INVALID`, `UPSTREAM_SECRET_LITERAL`, `UPSTREAM_TOOL_COLLISION` or `UPSTREAM_DRIFT_REFUSED`. A connector adds no code of its own.

## Authoritative types

[`scion_sdk/mcp/upstreams/model.py`](https://github.com/Knuckles-Team/scion-sdk/blob/main/scion_sdk/mcp/upstreams/model.py) defines `UpstreamDecl` and the refusal set.

## Test vectors

[`tests/test_connector_builder_api_surface.py`](https://github.com/Knuckles-Team/universal-skills/blob/main/tests/test_connector_builder_api_surface.py) builds the declaration under each setting. [`tests/test_connector_builder_connector_scaffold.py`](https://github.com/Knuckles-Team/universal-skills/blob/main/tests/test_connector_builder_connector_scaffold.py) covers the wrapped mode.
