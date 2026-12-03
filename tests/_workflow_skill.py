"""Structured reader and assertions for finance workflow skills (the US-FINANCE workflow specs).

A workflow SKILL.md has frontmatter, a numbered ``## Steps`` list, ``### Step N`` blocks, a
``## Failure recovery`` table and an ``## Output`` section. The helpers parse that layout so
each spec row can assert one observable property of the skill text. Nothing here reads a
network, a clock or market data.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "universal_skills" / "skills"

#: The tool assignments the trading-team workflows declare for their four specialist agents.
FLEET_TOOLS = {
    "data-fetcher": ["graph_query", "sx_search"],
    "compute-engine": ["graph_analyze"],
    "risk-assessor": ["graph_query", "graph_analyze"],
    "report-generator": ["graph_write", "document_tools"],
}
_HEADING = re.compile(
    r"^### Step (?P<num>\d+): (?P<title>.+?)"
    r"(?: \[skill: (?P<skill>[\w-]+)\])?"
    r"(?: \[depends_on: (?P<deps>[^\]]+)\])?\s*$"
)
_EXPECTED = re.compile(r"^Expected: `([^`]+)`", re.M)
_TICKED = re.compile(r"`([^`]+)`")


def slug(title: str) -> str:
    """The identifier a ``depends_on`` entry uses for a step title."""
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


@dataclass
class Step:
    number: int
    title: str
    skill: str | None
    depends_on: list[str]
    text: str
    agent: str | None = None
    tools: list[str] = field(default_factory=list)

    @property
    def expected(self) -> str | None:
        found = _EXPECTED.search(self.text)
        return found.group(1) if found else None


class Workflow:
    """One parsed workflow SKILL.md."""

    def __init__(self, name: str) -> None:
        self.name = name
        raw = (SKILLS / name / "SKILL.md").read_text(encoding="utf-8")
        _, head, self.body = raw.split("---", 2)
        loaded: dict = yaml.safe_load(head)
        # Portable frontmatter keeps every key beyond the standard ones under `metadata`.
        self.meta: dict = {**loaded.get("metadata", {}), **loaded}

    def section(self, heading: str) -> str:
        """Text of ``## heading`` up to the next level-2 heading."""
        match = re.search(rf"^## {re.escape(heading)}\s*$", self.body, re.M)
        assert match, f"{self.name}: no '## {heading}' section"
        rest = self.body[match.end() :]
        end = re.search(r"^## ", rest, re.M)
        return rest[: end.start()] if end else rest

    def numbered(self) -> list[str]:
        """The numbered one-line steps of the ``## Steps`` section, in order."""
        lines: list[str] = []
        for ln in self.section("Steps").splitlines():
            if re.match(r"^\d+\. ", ln):
                lines.append(ln)
            elif lines and re.match(r"^\s+- (Run|Verify):", ln):
                # A compiled step keeps its run and verify lines under the step line.
                lines[-1] += " " + ln.strip()
        assert lines, f"{self.name}: no numbered steps"
        return lines

    def steps(self) -> list[Step]:
        """The ``### Step N`` blocks of the skill, in document order."""
        lines = self.body.splitlines()
        found: list[Step] = []
        current: Step | None = None
        for line in lines:
            head = _HEADING.match(line)
            if head:
                deps = [d.strip() for d in (head["deps"] or "").split(",") if d.strip()]
                current = Step(int(head["num"]), head["title"], head["skill"], deps, "")
                found.append(current)
            elif line.startswith("## "):
                current = None
            elif current is not None:
                current.text += line + "\n"
        for step in found:
            agent = re.search(r"^\*\*Agent\*\*: `([^`]+)`", step.text, re.M)
            tools = re.search(r"^\*\*Tools\*\*: `([^`]+)`", step.text, re.M)
            step.agent = agent.group(1) if agent else None
            step.tools = [t.strip() for t in tools.group(1).split(",")] if tools else []
        assert found, f"{self.name}: no '### Step N' blocks"
        return found

    def step(self, number: int) -> Step:
        for step in self.steps():
            if step.number == number:
                return step
        raise AssertionError(f"{self.name}: no Step {number}")

    def recovery(self) -> list[tuple[str, str, str]]:
        """(failure, cause, recovery) for each row of the failure recovery table."""
        rows = []
        for line in self.section("Failure recovery").splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if (
                len(cells) == 3
                and not set(cells[0]) <= {"-", " "}
                and cells[0] != "Failure"
            ):
                rows.append((cells[0], cells[1], cells[2]))
        assert rows, f"{self.name}: empty failure recovery table"
        return rows

    # -- assertions shared by the spec rows ---------------------------------------------

    def check_skill_step(
        self, number: int, skill: str, inputs: list[str], output: str
    ) -> None:
        """A ``$skill`` step: right skill, inputs, expected output, order and one-line verify."""
        step = self.step(number)
        assert step.skill == skill
        assert f"`${skill}`" in step.text
        for name in inputs:
            assert name in step.text, f"Step {number} does not name input {name}"
        assert step.expected == output
        if number == 0:
            assert step.depends_on == []
        else:
            assert step.depends_on == [f"Step {number - 1}"]
        assert self.meta["team_config"]["specialist_ids"][number] == skill
        line = self.numbered()[number]
        assert f"`${skill}`" in line and f"`{output}`" in line and "Verify that" in line

    def check_agent_step(
        self,
        number: int,
        agent: str,
        tools: list[str],
        output: str | None,
        tool_text: str | None = None,
    ) -> None:
        """An agent step: right agent and tools, expected output, and a one-line verify."""
        step = self.step(number)
        assert step.agent == agent
        assert step.tools == tools
        if output is not None:
            assert step.expected == output
        if tool_text is not None:
            assert tool_text in step.text
        line = self.numbered()[number - 1]
        assert "Verify that" in line
        if output is not None:
            assert f"`{output}`" in line

    def check_recovery(self, failure: str, *recovery: str) -> None:
        """One failure row names ``failure`` and its recovery column holds every phrase."""
        matches = [row for row in self.recovery() if failure.lower() in row[0].lower()]
        assert len(matches) == 1, (
            f"{self.name}: failure rows matching {failure!r}: {len(matches)}"
        )
        action = matches[0][2].lower()
        for phrase in recovery:
            assert phrase.lower() in action, (
                f"recovery lacks {phrase!r}: {matches[0][2]}"
            )

    def check_declares(
        self,
        mode: str,
        specialists: list[str],
        tools: dict[str, list[str]] | None = None,
    ) -> None:
        team = self.meta["team_config"]
        assert self.meta["skill_type"] == "workflow"
        assert self.meta["agent"]
        assert team["execution_mode"] == mode
        assert team["specialist_ids"] == specialists
        if tools is not None:
            assert team["tool_assignments"] == tools

    def check_output_phrase(self, phrase: str) -> None:
        assert phrase.lower() in " ".join(self.section("Output").split()).lower()

    def check_depends_chain(self) -> list[tuple[int, list[str]]]:
        """Every ``depends_on`` entry names an earlier step, by title slug or ``Step N``."""
        known: set[str] = set()
        edges: list[tuple[int, list[str]]] = []
        for step in self.steps():
            deps = [slug(d) for d in step.depends_on if d != "none"]
            for dep in deps:
                assert dep in known, (
                    f"Step {step.number} depends on unknown or later step {dep}"
                )
            edges.append((step.number, deps))
            known |= {slug(step.title), f"step-{step.number}"}
        return edges
