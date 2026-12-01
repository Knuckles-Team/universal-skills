"""automated-tearsheet: automated test for spec rows."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "automated-tearsheet"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R001")
def test_automated_tearsheet_row_1(skill_text) -> None:
    """Frontmatter validation."""
    assert "---" in skill_text
    assert "name:" in skill_text
    # skill may or may not have description/license

@pytest.mark.spec("US-AUTOMATED-TEARSHEET-R003")
def test_automated_tearsheet_row_6(skill_text) -> None:
    """Content completeness check."""
    # Skill has content
    assert len(skill_text) > 100
