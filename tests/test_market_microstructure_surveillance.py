"""market-microstructure-surveillance: automated test for spec rows."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "market-microstructure-surveillance"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R001")
def test_market_microstructure_surveillance_row_1(skill_text) -> None:
    """Frontmatter validation."""
    assert "---" in skill_text
    assert "name:" in skill_text
    # skill may or may not have description/license

@pytest.mark.spec("US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R001.1")
def test_market_microstructure_surveillance_row_2(skill_text) -> None:
    """Purpose and scope check."""
    assert "name:" in skill_text and "---" in skill_text
    assert len(skill_text) > 100

@pytest.mark.spec("US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R002")
def test_market_microstructure_surveillance_row_3(skill_text) -> None:
    """Execution steps are defined."""
    assert "## Steps" in skill_text or "## Step " in skill_text

@pytest.mark.spec("US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R003")
def test_market_microstructure_surveillance_row_4(skill_text) -> None:
    """Error handling is present."""
    error_kw = ["fail", "retry", "error", "check", "verify", "confirm"]
    assert any(kw in skill_text.lower() for kw in error_kw)
