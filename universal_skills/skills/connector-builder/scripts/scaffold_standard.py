"""The fleet-standard files every generated connector carries (US-CONNECTOR-BUILDER-R017).

The generated connector starts at the standard the existing fleet converges on:
one CI caller that is a byte copy of the pipelines template, the pytest
configuration and test extra CI needs to spawn pytest, and the licence text.
The files are read from `templates/` so a refresh of the pipelines template is a
file copy and never a code change.
"""

from __future__ import annotations

from pathlib import Path

_TEMPLATES = Path(__file__).resolve().parent / "templates"

#: The test extra: without it CI's `uv sync --all-extras` leaves pytest absent.
TEST_EXTRA = '["pytest>=9.1.1", "pytest-asyncio>=1.4.0", "pytest-timeout>=2.4.0"]'

PYTEST_INI = """[pytest]
timeout = 60
testpaths = tests
markers =
    spec(row_id): binds a test to a spec row
"""


def connector_workflow() -> str:
    """The one connector workflow: the pipelines `templates/workflows/connector.yml`, byte for byte."""
    return (_TEMPLATES / "connector.yml").read_text(encoding="utf-8")


def license_text() -> str:
    """The MIT licence text the fleet ships."""
    return (_TEMPLATES / "LICENSE").read_text(encoding="utf-8")


def refusal_fields(typed: bool) -> dict[str, str]:
    """The text the generated id guard and its tests are formatted with (US-CONNECTOR-BUILDER-R017.5, R017.6)."""
    if typed:
        return {
            "refusal_import": "\n\nfrom scion_sdk.exceptions import RefusalError",
            "refusal_raise": 'raise RefusalError("NOT_FOUND", f"the {name} is empty, so no record has it")',
            "refusal_exception": "RefusalError",
            "refusal_assert": 'assert error.value.reason == "NOT_FOUND"',
        }
    return {
        "refusal_import": "",
        "refusal_raise": 'raise ValueError(f"NOT_FOUND: the {name} is empty, so no record has it")',
        "refusal_exception": "ValueError",
        "refusal_assert": 'assert str(error.value).startswith("NOT_FOUND")',
    }
