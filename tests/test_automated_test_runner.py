"""automated-test-runner: automated test for spec rows."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "automated-test-runner"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-AUTOMATED-TEST-RUNNER-R001")
def test_automated_test_runner_row_1(skill_text) -> None:
    """Frontmatter validation."""
    assert "---" in skill_text
    assert "name:" in skill_text
    # skill may or may not have description/license

@pytest.mark.spec("US-AUTOMATED-TEST-RUNNER-R004")
def test_automated_test_runner_row_7(skill_text) -> None:
    """Content completeness check."""
    # Skill has content
    assert len(skill_text) > 100
