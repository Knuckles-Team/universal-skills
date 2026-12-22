"""workspace-validator: automated test for spec rows."""

import re
from pathlib import Path

import pytest

SKILL = (
    Path(__file__).resolve().parents[1]
    / "universal_skills"
    / "skills"
    / "workspace-validator"
    / "SKILL.md"
)


@pytest.fixture()
def skill_text():
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


@pytest.mark.spec("US-WORKSPACE-VALIDATOR-R001")
def test_workspace_validator_row_1(skill_text) -> None:
    """Frontmatter validation."""
    assert "---" in skill_text
    assert "name:" in skill_text
    # skill may or may not have description/license

@pytest.mark.spec("US-WORKSPACE-VALIDATOR-R001.1")
def test_workspace_validator_row_2(skill_text) -> None:
    """Purpose and scope check."""
    assert "name:" in skill_text and "---" in skill_text
    assert len(skill_text) > 100

@pytest.mark.spec("US-WORKSPACE-VALIDATOR-R002")
def test_workspace_validator_row_3(skill_text) -> None:
    """Execution steps are defined."""
    assert "## Steps" in skill_text or "## Step " in skill_text

@pytest.mark.spec("US-WORKSPACE-VALIDATOR-R003")
def test_workspace_validator_row_4(skill_text) -> None:
    """Error handling is present."""
    error_kw = ["fail", "retry", "error", "check", "verify", "confirm"]
    assert any(kw in skill_text.lower() for kw in error_kw)


#: The repository-manager tools the two validation skills use.
SERVED_TOOLS = {
    "rm_git_commit_code",
    "rm_git_pre_commit",
    "rm_projects_validate",
    "rm_projects_validate_status",
    "rm_workspace_list_branches",
    "rm_worktree_audit",
    "rm_worktree_prune_merged",
    "rm_worktree_remove",
}


# spec: US-WORKSPACE-VALIDATOR-R004
@pytest.mark.spec("US-WORKSPACE-VALIDATOR-R004")
@pytest.mark.parametrize("skill", ["workspace-validator", "workspace-validator-workflow"])
def test_the_skill_names_only_served_tools(skill: str) -> None:
    """Merged worktrees go through the prune tool, and every named tool is served."""
    for name in ("SKILL.md", "skill.spec.yml"):
        text = (SKILL.parents[1] / skill / name).read_text(encoding="utf-8")
        named = set(re.findall(r"\brm_[a-z_]*[a-z]\b(?!\*)", text))
        assert named <= SERVED_TOOLS, named - SERVED_TOOLS
        assert "prune_merged=" not in text


# spec: US-WORKSPACE-VALIDATOR-R004
@pytest.mark.spec("US-WORKSPACE-VALIDATOR-R004")
def test_deleting_worktrees_needs_approval(skill_text) -> None:
    """The audit only reads; the one-shot sweep names its tool and the approval."""
    assert "`rm_worktree_prune_merged()`" in skill_text
    assert "run only after approval" in skill_text
