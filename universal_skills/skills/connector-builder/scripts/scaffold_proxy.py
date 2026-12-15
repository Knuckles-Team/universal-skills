"""The optional upstream MCP server of an API connector (US-CONNECTOR-BUILDER-R015.5).

The generated connector serves the SDK's condensed surface over its API operations. `--upstream-proxy` adds
`upstreams.py`, which declares the provider's own MCP server as one SDK upstream
while a per-connector switch is on. The switch is off by default, so the API tools
are the only tools until an operator turns it on. The SDK owns the routing, the
pool, the health and the drift check; this module writes data only.
"""

from __future__ import annotations

UPSTREAMS = """\"\"\"The optional {Display} upstream MCP server, declared only while its switch is on.

The switch `{upper}_UPSTREAM_PROXY` is off by default. While it is off, or while
`{upper}_UPSTREAM_URL` is unset, the connector serves its API tools alone. The
SDK owns the transport, the routing, the pool, the health and the drift check.
The repository ships no host: the URL, the credential and the fingerprint are
deployment settings.
\"\"\"

from __future__ import annotations

from scion_sdk.config import setting
from scion_sdk.mcp.upstreams import UpstreamDecl

__all__ = ["NAMESPACE", "SWITCH_SETTING", "UPSTREAMS", "build_upstreams"]

#: Upstream tools are served as ``<NAMESPACE>_<upstream tool>``.
NAMESPACE = "{short_snake}up"
SWITCH_SETTING = "{upper}_UPSTREAM_PROXY"
URL_SETTING = "{upper}_UPSTREAM_URL"
FINGERPRINT_SETTING = "{upper}_UPSTREAM_FINGERPRINT"
#: The credential is a reference; the SDK resolves it per call.
CREDENTIAL = "env://{upper}_TOKEN"


def build_upstreams() -> tuple[UpstreamDecl, ...]:
    \"\"\"The upstream declaration while the switch is on and a URL is set, else none.\"\"\"
    url = setting(URL_SETTING, "")
    if not setting(SWITCH_SETTING, False) or not url:
        return ()
    return (
        UpstreamDecl(
            name=NAMESPACE,
            kind="http",
            url=url,
            credential=CREDENTIAL,
            tls_profile=setting("{upper}_TLS_PROFILE", "") or None,
            activation="active",
            expected_fingerprint=setting(FINGERPRINT_SETTING, "") or None,
            on_drift="refuse",
        ),
    )


UPSTREAMS: tuple[UpstreamDecl, ...] = build_upstreams()
"""


def connector_init(text: str) -> str:
    """The connector module with the upstream declaration passed to `Connector`."""
    text = text.replace("from .auth import get_client\n", "from .auth import get_client\nfrom .upstreams import UPSTREAMS\n")
    return text.replace("    get_client=get_client,\n", "    get_client=get_client,\n    upstreams=UPSTREAMS,\n")
