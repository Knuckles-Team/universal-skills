"""spec-red-team and the plan step's readiness formula (US-SPECREADY)."""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parents[1]
RED_TEAM = REPO / "universal_skills" / "skills" / "spec-red-team" / "SKILL.md"
PLAN_OVERLAY = REPO / "universal_skills" / "overlays" / "speckit-plan" / "10-workspace.md"
PLAN_SKILL = REPO / "universal_skills" / "skills" / "speckit-plan" / "SKILL.md"
SKILLS = REPO / "universal_skills" / "skills"
AGENTS = REPO / "AGENTS.md"

FORMULA_STEPS = (
    "Grounding",
    "Row shape",
    "Failure modes",
    "Lifecycles",
    "Assumptions",
    "Gap sweep",
    "Contradictions",
    "Alternatives",
    "Review",
)


def _frontmatter(text: str) -> dict:
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert match, "SKILL.md needs frontmatter"
    return yaml.safe_load(match.group(1))


@pytest.mark.spec("US-SPECREADY-R001")
def test_red_team_skill_has_review_sections() -> None:
    text = RED_TEAM.read_text(encoding="utf-8")
    front = _frontmatter(text)
    assert front["name"] == "spec-red-team"
    assert len(front["description"]) <= 400
    assert front["metadata"]["skill_type"] == "skill"
    for heading in ("## Independence", "## Attacks", "## Closing findings", "## Steps"):
        assert heading in text, heading
    for attack in (
        "Code truth",
        "Invented behaviour",
        "Failure-mode matrix",
        "Research",
        "Contradictions",
        "Public text",
    ):
        assert f"**{attack}.**" in text, attack
    for scope in (
        "other rows of this repository",
        "cross-repository row index",
        "constitution",
        "ecosystem boundaries",
    ):
        assert scope in text, scope
    assert "- Reviewer: <your label, different from the Author line>" in text
    assert "Closed by: decided D-" in text
    assert "Closed by: <row ID of this spec>" in text
    assert "Never leave an `R-n` open." in text
    assert "spec-red-team" in AGENTS.read_text(encoding="utf-8")


@pytest.mark.spec("US-SPECREADY-R002")
def test_plan_step_states_readiness_formula() -> None:
    for path in (PLAN_OVERLAY, PLAN_SKILL):
        text = path.read_text(encoding="utf-8")
        section = text.split("## Spec readiness", 1)
        assert len(section) == 2, f"{path.name} lacks the Spec readiness section"
        body = section[1]
        for number, step in enumerate(FORMULA_STEPS, 1):
            assert f"{number}. **{step}.**" in body, (path.name, step)
        assert "`spec-red-team`" in body
        assert "only when Phase 0 lists unknowns" not in text


def test_specify_and_tasks_call_the_spec_generator() -> None:
    # spec: US-SPECREADY-R003
    specify = (SKILLS / "speckit-specify" / "SKILL.md").read_text(encoding="utf-8")
    tasks = (SKILLS / "speckit-tasks" / "SKILL.md").read_text(encoding="utf-8")
    assert "pipelines-hook spec new <family>" in specify and "pipelines-hook spec add-row <family> <parent>" in specify
    assert "pipelines-hook spec parts" in specify and "#how-to-add-a-requirement" in specify
    assert "Resolve the template with" not in specify
    assert "`pipelines-hook spec add-row` already write one task line per new row" in tasks
