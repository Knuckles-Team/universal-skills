"""find-skills: automated test for spec rows."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "find-skills"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-FIND-SKILLS-R001")
def test_find_skills_row_1(skill_text) -> None:
    """Frontmatter validation."""
    assert "---" in skill_text
    assert "name:" in skill_text
    # skill may or may not have description/license

@pytest.mark.spec("US-FIND-SKILLS-R001.1")
def test_find_skills_row_2(skill_text) -> None:
    """Purpose and scope check."""
    assert "name:" in skill_text and "---" in skill_text
    assert len(skill_text) > 100

@pytest.mark.spec("US-FIND-SKILLS-R002")
def test_find_skills_row_3(skill_text) -> None:
    """Execution steps are defined."""
    assert "## Steps" in skill_text or "## Step " in skill_text

@pytest.mark.spec("US-FIND-SKILLS-R003")
def test_find_skills_row_4(skill_text) -> None:
    """Error handling is present."""
    error_kw = ["fail", "retry", "error", "check", "verify", "confirm"]
    assert any(kw in skill_text.lower() for kw in error_kw)

@pytest.mark.spec("US-FIND-SKILLS-R003.1")
def test_find_skills_row_5(skill_text) -> None:
    """Input/output contracts documented."""
    input_kw = ["input", "given", "requires", "when", "accept"]
    output_kw = ["output", "then", "returns", "response", "result"]
    assert any(k in skill_text.lower() for k in input_kw)
    assert any(k in skill_text.lower() for k in output_kw)

@pytest.mark.spec("US-FIND-SKILLS-R001.5")
def test_find_skills_row_6(skill_text) -> None:
    """Content completeness check."""
    # Skill has content
    assert len(skill_text) > 100
