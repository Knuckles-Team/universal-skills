"""US-CONTENT-R017: the connector builder is owned by scion-sdk, not by this catalog."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.spec("US-CONTENT-R017")
def test_the_catalog_holds_no_connector_builder() -> None:
    assert not (ROOT / "universal_skills/skills/connector-builder").exists()
    assert not (ROOT / "specs/connector-builder").exists()
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    extras = project["project"]["optional-dependencies"]
    assert "connector-builder" not in extras
    assert not any("connector-builder" in value for value in extras["all"])
    package_data = project["tool"]["setuptools"]["package-data"]
    assert not any("connector-builder" in key for key in package_data)
    audit = (ROOT / "docs/skill-catalog-audit.md").read_text(encoding="utf-8")
    assert "`connector-builder`" not in audit
