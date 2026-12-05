"""Generated operation-bound vendor client and SDK MCP tool registration."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

import regex
from scion_sdk.config import setting
from scion_sdk.http.client import build_http_client
from scion_sdk.http.options import HttpClientOptions
from scion_sdk.http.retry import RetryPolicy
from scion_sdk.mcp.concurrency import run_blocking
from fastmcp.tools import Tool, ToolResult
from fastmcp.tools.base import InputRequiredToolResult
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import ValidationError
from jsonschema.validators import extend
from mcp.types import InputRequiredResult, ToolAnnotations
from pydantic import Field

from .openapi_auth_scheme import credential_headers
from .openapi_execution import confirm_write, require_authorization, require_origin
from .openapi_request import body_options, parameters
from .openapi_response import decode_body, read_body, require_response_status
from .parity.openapi_discovery import configure_discovery

CONTRACT = json.loads(Path(__file__).with_name("openapi_contract.json").read_text())
MAX_BYTES = 16 * 1024 * 1024


def _pattern(*arguments):
    """Adapt the four-argument jsonschema keyword callback."""
    _validator, pattern, instance, _schema = arguments
    if (
        isinstance(instance, str)
        and regex.search(pattern, instance, timeout=0.1) is None
    ):
        yield ValidationError("String does not satisfy its pattern")


def _format(*arguments):
    """Require actual format assertions; retain OpenAPI representation annotations."""
    validator, name, _instance, _schema = arguments
    if name in {"int32", "int64", "float", "double", "binary", "byte", "password"}:
        return
    checker = validator.format_checker
    if checker is None or name not in checker.checkers:
        raise RuntimeError(f"Required OpenAPI format checker is unavailable: {name}")
    yield from Draft202012Validator.VALIDATORS["format"](*arguments)


SchemaValidator = extend(Draft202012Validator, {"pattern": _pattern, "format": _format})


def validate(value, definition):
    """Validate without disclosing caller input or provider response values."""
    validator = SchemaValidator(definition, format_checker=FormatChecker())
    if next(validator.iter_errors(value), None) is not None:
        raise ValueError("Value does not satisfy the declared OpenAPI schema")


class OpenApiClientBase:
    """Dispatch only catalogued actions; perform each HTTP request exactly once."""

    def __init__(
        self,
        base_url,
        auth,
        tls_profile=None,
        *,
        credential_scheme=None,
        write_mode="read-only",
        allow_plaintext=False,
        transport=None,
    ):
        if write_mode not in {"read-only", "read-write"}:
            raise ValueError("Unsupported OpenAPI write mode")
        require_origin(
            base_url,
            credential_scheme=credential_scheme,
            allow_plaintext=allow_plaintext,
        )
        self.session = build_http_client(
            HttpClientOptions(
                base_url=base_url,
                auth=auth,
                tls=tls_profile,
                retry=RetryPolicy(max_attempts=1),
                allow_plaintext=allow_plaintext,
                timeout=30.0,
            ),
            transport=transport,
        )
        self.credential_scheme = credential_scheme
        self.allow_writes = write_mode == "read-write"

    def close(self):
        self.session.close()

    def execute(self, domain: str, arguments: dict[str, Any]):
        if domain not in CONTRACT["domains"]:
            raise ValueError("Unknown domain")
        validate(arguments, CONTRACT["schemas"][domain][0])
        operation = CONTRACT["operations"][arguments["action"]]
        if operation["domain"] != domain:
            raise ValueError("Action is outside this domain")
        require_authorization(operation, CONTRACT)
        if not operation["read_only"] and not self.allow_writes:
            raise PermissionError("Writes require explicit operator enablement")
        self._require_credentials(operation["security"])
        path, query, headers = parameters(
            operation,
            arguments,
            credential_headers=credential_headers(CONTRACT["security_schemes"]),
        )
        target = self.session.base_url.join(path)
        origin = self.session.base_url
        if (target.scheme, target.host, target.port) != (
            origin.scheme,
            origin.host,
            origin.port,
        ):
            raise ValueError(
                "Operation must stay within the configured provider origin"
            )
        options = {"params": query, "headers": headers, "follow_redirects": False}
        if "body" in arguments:
            body = body_options(
                operation,
                arguments["body"],
                definitions=CONTRACT["definitions"],
                max_bytes=MAX_BYTES,
            )
            options["headers"].update(body.pop("headers", {}))
            options.update(body)
        return self._send(operation, path, options)

    def _require_credentials(self, requirements):
        if requirements and not any(
            not choice or set(choice) == {self.credential_scheme}
            for choice in requirements
        ):
            raise PermissionError("Action requires a supported credential reference")

    def _send(self, operation, path, options):
        deadline = time.monotonic() + 60
        with self.session.stream(operation["method"], path, **options) as response:
            require_response_status(operation, response.status_code)
            body = read_body(response, MAX_BYTES, deadline=deadline)
            content_type, data = decode_body(operation, response, body)
            result = {
                "action": operation["action"],
                "status": response.status_code,
                "content_type": content_type,
                "data": data,
            }
            validate(result, CONTRACT["schemas"][operation["domain"]][1])
            return result


def operation_tool_name(action):
    """Stable snake_case MCP tool name for one OpenAPI operationId."""
    name = regex.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", action)
    return regex.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name).lower()


def operation_input_schema(action):
    """The operation's own input schema: its fields without the ``action`` key."""
    source = CONTRACT["operations"][action]["input"]
    inputs = json.loads(json.dumps(source))
    inputs.get("properties", {}).pop("action", None)
    inputs["required"] = [key for key in inputs.get("required", []) if key != "action"]
    inputs["$defs"] = CONTRACT["definitions"]
    return inputs


def operation_annotations(operation):
    """Annotations from the HTTP verb: GET read-only, DELETE destructive."""
    method = operation["method"]
    read_only = method in {"GET", "HEAD", "OPTIONS"}
    return ToolAnnotations(
        title=operation.get("summary") or operation["action"],
        readOnlyHint=read_only,
        destructiveHint=method == "DELETE",
        idempotentHint=method in {"GET", "HEAD", "OPTIONS", "PUT", "DELETE"},
        openWorldHint=True,
    )


class OpenApiTool(Tool):
    """One OpenAPI operation, its typed inputs, and its declared responses."""

    domain: str = Field(exclude=True)
    action: str = Field(exclude=True)
    client_factory: Any = Field(exclude=True)

    async def run(self, arguments):
        validate(arguments, self.parameters)
        arguments = {**arguments, "action": self.action}
        operation = CONTRACT["operations"][self.action]
        require_authorization(operation, CONTRACT)
        client = self.client_factory()
        confirmation = await confirm_write(operation, arguments, client)
        if isinstance(confirmation, InputRequiredResult):
            return InputRequiredToolResult(confirmation)
        result = await run_blocking(client.execute, self.domain, arguments)
        return ToolResult(structured_content=result)


def register_domain(mcp, domain, client_factory):
    """Register one MCP tool per OpenAPI operation of ``domain``."""
    configure_discovery(mcp, setting("__PACKAGE_ENV___MCP_CLIENT_BUDGET"))
    outputs = CONTRACT["schemas"][domain][1]
    for action in CONTRACT["domains"][domain]:
        operation = CONTRACT["operations"][action]
        mcp.add_tool(
            OpenApiTool(
                name=operation_tool_name(action),
                domain=domain,
                action=action,
                client_factory=client_factory,
                description=operation.get("summary") or action,
                parameters=operation_input_schema(action),
                output_schema=outputs,
                tags={domain, "operation"},
                annotations=operation_annotations(operation),
            )
        )
