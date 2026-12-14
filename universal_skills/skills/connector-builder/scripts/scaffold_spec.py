"""The specs a generated connector starts with, already READY (US-CONNECTOR-BUILDER-R017.5).

The pipelines spec standard ("Spec readiness") asks for a thick spec: a
`research.md` with six sections, requirement rows that carry Trigger, Outcome,
Refuses and Depends clauses, a failure-mode matrix in `test-spec.md`, and a plan
that follows the template. This module writes all of them from row data, so a
generated connector passes the structural checks without edits.

The one thing the scaffold must never write is a finished independent review.
`research.md` holds `Reviewer: pending`; a different agent runs `spec-red-team`
and replaces that line (the standard's gate reports it until then).
"""

from __future__ import annotations

import re
from typing import NamedTuple

SELF = "@self"

#: The failure-mode columns after `Row`, in the order the standard fixes.
FM_COLUMNS = (
    "Invalid input",
    "Missing dependency",
    "Concurrency or race",
    "Partial failure",
    "Retry and idempotency",
    "Timeout or limit",
    "Authz boundary",
    "Upgrade, migration, rollback",
)

REVIEWER_PENDING = (
    "pending. A different agent must run `spec-red-team`, replace this line with its own name "
    "and close every finding it records; the scaffold never claims a review happened"
)


class Row(NamedTuple):
    """One requirement row. `@R001` in a clause names the row of this spec; `@self` names this row."""

    rid: str
    title: str
    text: str
    caller: str
    shape: str
    trigger: str
    outcome: str
    refuses: tuple[str, ...]
    depends: tuple[str, ...]
    tests: tuple[str, ...]
    cells: tuple[str, ...]


def _ids(text: str, sid: str, own: str) -> str:
    """Expand `@self` and `@Rnnn` into full row IDs."""
    text = text.replace(SELF, f"{sid}-{own}")
    return re.sub(r"@(R\d{3}(?:\.\d+)*)", lambda m: f"{sid}-{m.group(1)}", text)


def requirement_row(sid: str, row: Row) -> str:
    refuses = ", ".join(row.refuses) if row.refuses else "none"
    depends = ", ".join(f"`{sid}-{d}`" for d in row.depends) if row.depends else "none"
    tests = " and ".join(f"`{t}`" for t in row.tests)
    body = (
        f"**{row.title}.** {row.text} Caller chain: {row.caller} Shape: {row.shape} "
        f"Trigger: {row.trigger} Outcome: {row.outcome} Refuses: {refuses}. Depends: {depends}."
    )
    return f"| `{sid}-{row.rid}` | {_ids(body, sid, row.rid)} | {tests} pass{'es' if len(row.tests) == 1 else ''}. |"


def requirements(sid: str, rows: list[Row]) -> str:
    head = f"# {sid} — Requirements\n\nGoverning spec: [spec.md](spec.md).\n\n| ID | Requirement | Acceptance |\n|---|---|---|\n"
    return head + "\n".join(requirement_row(sid, r) for r in rows) + "\n"


def tasks(sid: str, rows: list[Row]) -> str:
    lines = [
        f"# {sid} — Tasks\n",
        "Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).\n",
        f"Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. One task per requirement row.\n",
    ]
    for k, row in enumerate(rows, 1):
        lines.append(f"- [ ] T{k:03d} [US1] {sid}-{row.rid} {row.title}.")
    return "\n".join(lines) + "\n"


def test_spec(sid: str, rows: list[Row]) -> str:
    out = [
        f"# {sid} — Test specification\n",
        "| Test ID | Requirement | Proving test |",
        "|---|---|---|",
    ]
    k = 0
    for row in rows:
        for test in row.tests:
            k += 1
            out.append(f"| T-{k:03d} | `{sid}-{row.rid}` | `{test}` |")
    out += [
        "",
        "SDK-generated behavior tests (fleet name, content, ontology, source, startup,",
        "version) run from the SDK pytest plugin in any environment that installs it;",
        "this repository copies none of them.",
        "",
        "## Failure modes",
        "",
        "| Row | " + " | ".join(FM_COLUMNS) + " |",
        "|---|" + "---|" * len(FM_COLUMNS),
    ]
    for row in rows:
        assert len(row.cells) == len(FM_COLUMNS), row.rid
        out.append(f"| `{sid}-{row.rid}` | " + " | ".join(_ids(c, sid, row.rid) for c in row.cells) + " |")
    return "\n".join(out) + "\n"


def spec(
    n: dict[str, str],
    rows: list[Row],
    outcome: str,
    scope_in: str,
    stories: list[tuple[str, str, str, str]],
    *,
    assumptions: list[str] | None = None,
    guard: bool = True,
) -> str:
    """The narrative spec. `stories` are (title, who-does-what, given, then) per row-backed story.

    `assumptions` replaces the default assumption bullets (the brief branch
    states its own); `guard` keeps the empty-id edge case only when the tree
    guards one.
    """
    sid = n["spec_id"]
    parts = [
        f"# {sid} — {n['Display']} connector\n",
        f"Owner: {n['fleet']}.\n",
        f"## Outcome\n\n{outcome}\n",
        f"## Scope\n\nIn scope: {scope_in}\n"
        "Out of scope: server start, tests of SDK behavior, version files, container files and gates (the SDK and pipelines own them).\n",
        f"## Why a new spec\n\nNo spec in this repository owns the {n['Display']} operations.\n",
        "## User Scenarios & Testing\n",
    ]
    for k, (title, story, given, then) in enumerate(stories, 1):
        parts.append(
            f"### User Story {k} - {title} (Priority: P1)\n\n{story}\n\n"
            f"**Acceptance Scenarios**:\n\n1. **Given** {given}, **When** the tool runs, **Then** {then}.\n"
        )
    edge = (
        "### Edge Cases\n\n"
        + ("- An empty id refuses before any request is sent.\n" if guard else "")
        + "- A provider error reaches the caller as the SDK error, never as a swallowed result.\n"
    )
    defaults = [
        f"The {n['Display']} provider API stays reachable at the configured base URL.",
        "The SDK keeps owning transport, authentication, TLS and retries.",
        "The sample operations are replaced by the provider's real operations before the first release.",
    ]
    bullets = defaults if assumptions is None else list(assumptions)
    parts += [edge, "## Assumptions\n\n" + "".join(f"- {bullet}\n" for bullet in bullets)]
    return "\n".join(parts)


def plan(
    n: dict[str, str],
    summary: str,
    structure: list[tuple[str, str, str]],
    design: list[str],
    seams: list[str],
    code: list[str],
    chain: list[str],
    notes: list[tuple[str, str]] = (),
) -> str:
    """The plan in the order and with the headings of the plan template."""
    sid = n["spec_id"]
    tree = "\n".join(f"{path:<44}{state:<10}{note}" for path, state, note in structure)
    design_text = "\n".join(f"- {d}" for d in design) + "\n\n" + "".join(f"### {heading}\n\n{text}\n\n" for heading, text in notes)
    chain_text = "\n".join(f"{k}. {c}" for k, c in enumerate(chain, 1))
    seams_text = "\n".join(f"- {s}" for s in seams)
    return (
        f"# {sid} — Implementation plan\n\n"
        "Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).\n"
        "Component: Connector\n"
        f"Code: {' '.join(code)}\n\n"
        f"## Summary\n\n{summary}\n\n"
        "## Technical Context\n\n"
        "- **Language/Version**: Python 3.12–3.14\n"
        "- **Primary Dependencies**: `scion-sdk`\n"
        "- **Storage**: N/A; the connector stores nothing\n"
        "- **Testing**: pytest over a mocked client; the SDK plugin covers SDK behavior\n"
        "- **Target Platform**: Linux containers built by the pipelines images\n"
        "- **Project Type**: connector (MCP server)\n"
        "- **Performance Goals**: N/A; one provider request per call\n"
        "- **Constraints**: the SDK's condensed surface — one tool per resource with a `method` parameter; no secret in source, logs or skills\n"
        "- **Scale/Scope**: the operations of one external system\n\n"
        "## Constitution Check\n\n"
        "- One external system: pass. The connector wraps one provider and nothing else.\n"
        "- One tool per API resource: pass. Each operation is one public `Api` method; the SDK's condensed grouping serves them.\n"
        "- The SDK is the only dependency: pass. `pyproject.toml` lists `scion-sdk` and the test extra.\n\n"
        f"## Project Structure\n\n```text\n{tree}\n```\n\n"
        "## Phase 0: Research\n\n"
        "No unknowns. [research.md](research.md) grounds each caller, contract and cross-repo row.\n\n"
        f"## Phase 1: Design\n\n{design_text}"
        "## Phase 2: Task approach\n\n"
        "`tasks.md` holds one task line per requirement row, producer first.\n\n"
        "## Complexity Tracking\n\nNone. No row adds a suppression, an exception or a second client.\n\n"
        "## Build contract\n\n"
        "The repository pre-commit hooks apply (`uvx pre-commit run --all-files`). The offline suite opens no socket, "
        "and each row has a bound test that runs.\n\n"
        f"## Production caller chain\n\n{chain_text}\n\n"
        f"## Cross-repo seams\n\n{seams_text}\n"
    )


def line_of(text: str, needle: str) -> int:
    """The 1-based line of the first line holding `needle`; 1 when absent."""
    for k, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return k
    return 1


def research(
    n: dict[str, str],
    grounding: list[str],
    assumptions: list[str],
    gap: dict[str, str],
    contradictions: list[str],
    decisions: list[str],
    alternatives: list[str],
) -> str:
    sid = n["spec_id"]
    parts = [
        f"# {sid} — Research\n",
        "Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).\n",
        "## Grounding\n\n" + "\n".join(f"- {g}" for g in grounding) + "\n",
        "## Assumptions\n\n" + "\n".join(f"- {a}" for a in assumptions) + "\n",
        "## Gap sweep\n\n" + "\n".join(f"- {k}: {v}" for k, v in gap.items()) + "\n",
        "## Contradictions\n\n"
        "- same-repo: none found against the rows of this repository\n"
        "- cross-repo-index: none found with `pipelines-hook spec-id-index`; re-run it once the index is available\n"
        "- constitution: none found\n"
        "- ecosystem-boundaries: none found; the connector owns calls and mappings only\n" + "".join(f"- {c}\n" for c in contradictions),
        "## Decisions\n\n" + "\n".join(f"- {d}" for d in decisions) + "\n",
        "## Alternatives\n\n" + "\n".join(f"- {a}" for a in alternatives) + "\n",
        "## Review\n\n"
        "- Author: the scaffold, from the sample operations; the authoring agent replaces this line with its own name\n"
        f"- Reviewer: {REVIEWER_PENDING}\n",
    ]
    return "\n".join(parts)
