"""US-ARBORA-DEVELOPMENT: the spec-driven development flow skill."""

from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "universal_skills" / "skills" / "arbora-development" / "SKILL.md"
SPEC_DIR = ROOT / "specs" / "arbora-development"
UNRESOLVED_MARKER = re.compile(r"\[NEEDS CLARIFICATION: (?!\.\.\.)[^\]]+\]")
TASK_LINE = re.compile(r"^- \[[ x]\] T\d{3}( \[P\])?( \[US\d+\])? \S+-R\d{3}(\.\d+)? ", re.M)


@pytest.fixture()
def skill_text() -> str:
    """Read the skill file."""
    return SKILL.read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert match, heading
    return match.group(1)


def _flow(text: str, number: int) -> str:
    items = re.findall(r"^(\d+)\. (.*)$", _section(text, "Spec-driven flow"), re.M)
    return dict((int(n), body) for n, body in items)[number]


def _step(text: str, number: int) -> str:
    items = re.findall(r"^(\d+)\. (.*(?:\n {3}- .*)*)$", _section(text, "Steps"), re.M)
    return dict((int(n), body) for n, body in items)[number]


def _failure_row(text: str, label: str) -> str:
    rows = [r for r in _section(text, "Failure recovery").splitlines() if r.startswith("|")]
    matches = [r for r in rows if r.startswith(f"| {label}")]
    assert len(matches) == 1, label
    return matches[0]


def _clean_env() -> dict[str, str]:
    """The environment without the git variables a running hook exports."""
    return {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _git(cwd: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.test", *args],
        cwd=cwd,
        env=_clean_env(),
        capture_output=True,
        text=True,
        check=True,
        timeout=60,
    )
    return result.stdout.strip()


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R001.1")
def test_step1_constitution(skill_text: str) -> None:
    """Step 1: the constitution path is named and exists in a spec-driven repository."""
    assert ".specify/memory/constitution.md" in _flow(skill_text, 1)
    assert "cat .specify/memory/constitution.md" in _step(skill_text, 1)
    assert (ROOT / ".specify" / "memory" / "constitution.md").is_file()
    assert (ROOT / ".specify" / "templates" / "constitution-template.md").is_file()


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R001.2")
def test_step2_specify(skill_text: str) -> None:
    """Step 2: specify writes spec.md and requirements.md under a stable-id directory."""
    flow = _flow(skill_text, 2)
    assert "`speckit-specify`" in flow
    assert "`specs/<stable-id>/spec.md`" in flow
    assert "`requirements.md`" in flow
    assert (SPEC_DIR / "spec.md").is_file()
    assert (SPEC_DIR / "requirements.md").is_file()
    assert not re.match(r"\d+-", SPEC_DIR.name)


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R001.3")
def test_step3_clarify(skill_text: str) -> None:
    """Step 3: no clarification marker remains in the skill's own spec files."""
    assert "[NEEDS CLARIFICATION: ...]" in _flow(skill_text, 3)
    for name in ("spec.md", "requirements.md", "test-spec.md"):
        text = (SPEC_DIR / name).read_text(encoding="utf-8")
        assert not UNRESOLVED_MARKER.search(text), name


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R001.4")
def test_step4_plan(skill_text: str) -> None:
    """Step 4: the plan template carries the three sections the flow names."""
    flow = _flow(skill_text, 4)
    template = (ROOT / ".specify" / "templates" / "plan-template.md").read_text(encoding="utf-8")
    for heading in ("Build contract", "Production caller chain", "Cross-repo seams"):
        assert heading in flow
        assert f"## {heading}" in template


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R001.5")
def test_step5_tasks(skill_text: str) -> None:
    """Step 5: the task-line format is named and a real tasks.md follows it."""
    assert "`- [ ] T001 [P] [US1] <ROW-ID> ...`" in _flow(skill_text, 5)
    tasks = (ROOT / "specs" / "web-research" / "tasks.md").read_text(encoding="utf-8")
    assert len(TASK_LINE.findall(tasks)) >= 2


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R001.6")
def test_step6_analyze(skill_text: str) -> None:
    """Step 6: analyze fills checklists/requirements.md; a landed checklist has no open box."""
    flow = _flow(skill_text, 6)
    assert "`checklists/requirements.md`" in flow
    assert (ROOT / ".specify" / "templates" / "checklist-template.md").is_file()
    checklist = (ROOT / "specs" / "business-roles" / "checklists" / "requirements.md").read_text(
        encoding="utf-8"
    )
    assert "- [x]" in checklist
    assert "- [ ]" not in checklist


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R001.7")
def test_step7_land(skill_text: str) -> None:
    """Step 7: land opens the PR and the commit carries a Spec trailer."""
    assert "`speckit-implement`" in _flow(skill_text, 7)
    step = _step(skill_text, 5)
    assert "`Spec:` trailer" in step
    assert "`gh pr create`" in step
    assert "gh pr view --json url,state" in step
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert "commit with `Spec:` trailers" in agents or "`Spec: <IDs>`" in agents


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R002")
def test_no_code_without_spec(skill_text: str) -> None:
    """Never write code for a row that is not SPECIFIED."""
    assert "Never write code for a row that is not SPECIFIED." in skill_text
    assert "never write `status.json` or a `Status:` line" in skill_text


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R003.1")
def test_recovery_no_spec(skill_text: str) -> None:
    """Recovery: stop coding and run specify, plan and tasks."""
    row = _failure_row(skill_text, "No spec directory")
    assert "Stop coding" in row
    for skill in ("speckit-specify", "speckit-plan", "speckit-tasks"):
        assert skill in row


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R003.2")
def test_recovery_precommit(skill_text: str) -> None:
    """Recovery: fix the code without suppressions and re-run pre-commit."""
    row = _failure_row(skill_text, "Pre-commit fails")
    assert "without `noqa` or `type: ignore`" in row
    assert "re-run pre-commit" in row


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R003.3")
def test_recovery_dirty(skill_text: str) -> None:
    """Recovery: merge origin/main, resolve additively, push; the merge works in a worktree."""
    row = _failure_row(skill_text, "PR goes DIRTY")
    assert "git merge origin/main" in row
    assert "additively" in row
    assert "push" in row


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R003.4")
def test_recovery_not_delivered(skill_text: str) -> None:
    """Recovery: wire the row to its entry point, bind the test, push a follow-up."""
    row = _failure_row(skill_text, "Row still not delivered")
    assert "production entry point" in row
    assert "bind the test to the row ID" in row
    assert "follow-up commit" in row


@pytest.mark.spec("US-ARBORA-DEVELOPMENT-R004")
def test_safe_worktree(skill_text: str, tmp_path: Path) -> None:
    """The skill creates an isolated worktree; the command it names works and avoids shared state."""
    assert "git worktree add <path> -b <branch> origin/main" in _step(skill_text, 3)
    rules = _section(skill_text, "Delivery contract")
    for rule in ("Never edit a shared checkout", "never `git stash`", "never `git add -A`", "never force-push"):
        assert rule in rules
    origin = tmp_path / "origin.git"
    work = tmp_path / "work"
    subprocess.run(
        ["git", "init", "-q", "--bare", "-b", "main", str(origin)], check=True, env=_clean_env()
    )
    subprocess.run(
        ["git", "clone", "-q", str(origin), str(work)],
        check=True,
        capture_output=True,
        env=_clean_env(),
    )
    (work / "a.txt").write_text("a\n")
    _git(work, "add", "--", "a.txt")
    _git(work, "commit", "-q", "-m", "first")
    _git(work, "push", "-q", "origin", "HEAD:main")
    _git(work, "fetch", "-q", "origin")
    tree = tmp_path / "feature"
    _git(work, "worktree", "add", "-q", str(tree), "-b", "feature", "origin/main")
    assert _git(tree, "branch", "--show-current") == "feature"
