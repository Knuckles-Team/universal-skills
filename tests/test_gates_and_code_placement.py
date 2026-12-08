"""gates-and-code-placement: automated test for spec rows."""

from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "gates-and-code-placement"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-GATES-AND-CODE-PLACEMENT-R001")
def test_gates_and_code_placement_row_1(skill_text) -> None:
    """Frontmatter validation."""
    assert "---" in skill_text
    assert "name:" in skill_text
    # skill may or may not have description/license

@pytest.mark.spec("US-GATES-AND-CODE-PLACEMENT-R001.1")
def test_gates_and_code_placement_row_2(skill_text) -> None:
    """Purpose and scope check."""
    assert "name:" in skill_text and "---" in skill_text
    assert len(skill_text) > 100

@pytest.mark.spec("US-GATES-AND-CODE-PLACEMENT-R002")
def test_gates_and_code_placement_row_3(skill_text) -> None:
    """Execution steps are defined."""
    assert "## Steps" in skill_text or "## Step " in skill_text

@pytest.mark.spec("US-GATES-AND-CODE-PLACEMENT-R003")
def test_gates_and_code_placement_row_4(skill_text) -> None:
    """Error handling is present."""
    error_kw = ["fail", "retry", "error", "check", "verify", "confirm"]
    assert any(kw in skill_text.lower() for kw in error_kw)

@pytest.mark.spec("US-GATES-AND-CODE-PLACEMENT-R004")
def test_gates_and_code_placement_row_5(skill_text) -> None:
    """Input/output contracts documented."""
    input_kw = ["input", "given", "requires", "when", "accept"]
    output_kw = ["output", "then", "returns", "response", "result"]
    assert any(k in skill_text.lower() for k in input_kw)
    assert any(k in skill_text.lower() for k in output_kw)

@pytest.mark.spec("US-GATES-AND-CODE-PLACEMENT-R005")
def test_gates_and_code_placement_row_6(skill_text) -> None:
    """The query-security gates are documented with their codes and policy."""
    assert "sql-interpolation" in skill_text
    assert "select-star" in skill_text
    assert "SQL_INTERPOLATION" in skill_text
    assert "SELECT_STAR" in skill_text
    assert "[tool.pipelines_hooks.sql_interpolation]" in skill_text
    assert "[tool.pipelines_hooks.select_star]" in skill_text
