"""US-SPECREADY: the readiness formula skills and the speckit overlays that carry it."""

from __future__ import annotations

from pathlib import Path

SK = Path(__file__).resolve().parent.parent / "universal_skills"


def _skill(name: str) -> str:
    return (SK / "skills" / name / "SKILL.md").read_text()


def test_readiness_skill_runs_steps_one_to_eight_in_order() -> None:
    # spec: US-SPECREADY-R001.1
    text = _skill("spec-readiness")
    marks = ["1. **Grounding", "2. **Row shape", "3. **Failure-mode", "4. **Lifecycles", "5. **Assumption", "6. **Gap", "7. **Contradiction", "8. **Alternatives"]
    positions = [text.index(m) for m in marks]
    assert positions == sorted(positions)


def test_red_team_skill_has_fixed_checklist_and_output_format() -> None:
    # spec: US-SPECREADY-R001.2
    text = _skill("spec-red-team")
    assert "You must not be the author" in text and "Closed by:" in text and "## Fixed checklist" in text


def test_specify_and_clarify_overlays_name_the_formula() -> None:
    # spec: US-SPECREADY-R001.3
    assert "spec-readiness" in _skill("speckit-specify") and "A-n" in _skill("speckit-clarify")


def test_tasks_refuses_a_spec_that_is_not_ready() -> None:
    # spec: US-SPECREADY-R001.4
    assert "stop and refuse" in _skill("speckit-tasks")


def test_analyze_reports_ready_findings() -> None:
    # spec: US-SPECREADY-R001.5
    assert "READY-*" in _skill("speckit-analyze")
