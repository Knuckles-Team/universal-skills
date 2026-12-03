#!/usr/bin/env python3
"""Fleet-wide cross-agent SKILL.md frontmatter portability gate (US-CONTENT-R007.1).

Every ``SKILL.md`` under the given roots must pass the strictest agent contract
(``AGENT_CONTRACTS["codex"]``) exactly as written, not only after the installer's
per-agent transform: the ``name`` equals the folder name and holds at most 64
lowercase letters, digits and hyphens; the ``description`` is one string of at most
1024 characters with its trigger; any key the contract does not allow at the top
level sits under ``metadata``. A failing skill is fixed in its own file; the gate
keeps no ceiling.

The Codex transform check (``_check_skill_md``) stays as a second view: it asserts
the transformed result is valid too, and recognizes a ``skill_type`` of the catalog.

Also scans skill bodies/scripts for hardcoded agent skill-root paths
(``~/.config/devin/skills``, ``~/.codex/skills``, ``~/.claude/skills``) — a skill
should never hardcode where IT ITSELF (or another skill) gets installed; that is
the installer's job. ``install.py`` (both ``universal-installer`` and
``mcp-installer``, which legitimately define the per-tool path maps) is
allow-listed.

CLI: positional ``roots`` (nargs="+") and ``--json``; exits non-zero on any violation.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        Path(__file__).resolve().parent.parent
        / "universal_skills"
        / "skills"
        / "universal-installer"
        / "scripts"
    ),
)
try:
    from adapters import AGENT_CONTRACTS, transform_frontmatter
except ImportError:  # pragma: no cover - adapters.py should always be importable here
    AGENT_CONTRACTS = {}
    transform_frontmatter = None

try:
    import yaml
except ImportError:  # pragma: no cover - yaml is a dev dependency
    yaml = None

_CONTRACT = AGENT_CONTRACTS.get("codex")
_SKILL_TYPES = ("skill", "workflow", "graph")
_KEBAB_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
_NAME_RE = re.compile(r"[a-z0-9-]{1,64}")
_DESCRIPTION_MAX = 1024

# A skill hardcoding where it (or any skill) installs to is the installer's job,
# not the skill's — flag it, except in the installers that legitimately own the
# per-tool path maps.
_HARDCODED_ROOT_RES = [
    re.compile(r"\.claude[/\\]skills"),
    re.compile(r"\.codex[/\\]skills"),
    re.compile(r"\.config[/\\]devin[/\\]skills"),
]
_ALLOWLISTED_SUFFIXES = (
    "universal-installer/scripts/install.py",
    "mcp-installer/scripts/install.py",
    # Explains the Codex contract's rationale in prose (not a hardcoded default).
    "universal-installer/scripts/adapters.py",
    # Legitimately define per-tool MCP-config path maps for the new MCP-wiring leg.
    "universal-installer/scripts/mcp_setup.py",
    # A cross-tool skill-DISCOVERY glob list (searches many tools' dirs to find
    # already-installed skills to grade) — not a hardcoded install default.
    "code-enhancer/scripts/grade_skills.py",
    # These are validation/normalization tools that inspect skill-root examples;
    # they do not choose an installation destination.
    "scripts/check_atomicity.py",
    "scripts/check_frontmatter_portability.py",
    "scripts/normalize_names.py",
)
_SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "build", "dist"}


def _split_frontmatter(text: str) -> tuple[str, str]:
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            return parts[1], parts[2]
    return "", text


def _check_skill_md(skill_md: Path, root: Path) -> list[str]:
    """Validate ``skill_md`` under the CODEX-transformed contract. Returns violation strings."""
    rel = skill_md.relative_to(root.parent) if root.parent in skill_md.parents else skill_md
    violations: list[str] = []
    if yaml is None or transform_frontmatter is None or _CONTRACT is None:
        return violations
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    transformed = transform_frontmatter(
        text, _CONTRACT, installed_name=skill_md.parent.name
    )
    fm_text, _ = _split_frontmatter(transformed)
    if not fm_text.strip():
        violations.append(f"{rel}: no frontmatter block (Codex cannot read it)")
        return violations
    try:
        data = yaml.safe_load(fm_text) or {}
    except Exception as e:  # noqa: BLE001
        violations.append(f"{rel}: transformed frontmatter fails to parse: {type(e).__name__}")
        return violations
    if not isinstance(data, dict):
        violations.append(f"{rel}: transformed frontmatter is not a mapping")
        return violations

    extra = set(data.keys()) - _CONTRACT.allowed_top_level
    if extra:
        violations.append(
            f"{rel}: disallowed top-level key(s) survive the Codex transform: "
            f"{sorted(extra)}"
        )

    desc = data.get("description")
    if not desc or not str(desc).strip():
        violations.append(f"{rel}: missing/empty `description` after transform")
    else:
        desc_s = str(desc)
        if len(desc_s) > 1024:
            violations.append(f"{rel}: `description` is {len(desc_s)} chars (> 1024 max)")
        if "<" in desc_s or ">" in desc_s:
            violations.append(f"{rel}: `description` still contains `<`/`>` after sanitization")

    orig_fm_text, _ = _split_frontmatter(text)
    try:
        orig_data = yaml.safe_load(orig_fm_text) or {}
    except Exception:  # noqa: BLE001
        orig_data = {}
    skill_type = None
    if isinstance(orig_data, dict):
        nested = orig_data.get("metadata")
        skill_type = orig_data.get("skill_type") or (nested.get("skill_type") if isinstance(nested, dict) else None)
    if skill_type is not None and skill_type not in _SKILL_TYPES:
        violations.append(
            f"{rel}: `skill_type` ({skill_type!r}) not one of {_SKILL_TYPES}"
        )

    name = data.get("name")
    dir_name = skill_md.parent.name
    if not name:
        violations.append(f"{rel}: missing `name` after transform")
    elif not _KEBAB_RE.match(str(name)):
        violations.append(f"{rel}: `name` ({name!r}) is not kebab-case")
    elif skill_type != "graph" and name != dir_name:
        # Skill-graph bundles/sub-nodes use qualified names (e.g. `trading-execution`
        # in dir `execution`): namespaced reference content, not top-level atomic/
        # workflow skills that agents route on, so name==dir is not required for them.
        violations.append(f"{rel}: `name` ({name!r}) != directory ({dir_name!r})")

    return violations


def check_untransformed(skill_md: Path, root: Path) -> list[str]:
    """Validate ``skill_md`` as written against the strictest contract, with no transform applied."""
    rel = skill_md.relative_to(root.parent) if root.parent in skill_md.parents else skill_md
    if yaml is None or _CONTRACT is None:
        return []
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    fm_text, _ = _split_frontmatter(text)
    if not fm_text.strip():
        return [f"{rel}: no frontmatter block"]
    try:
        data = yaml.safe_load(fm_text) or {}
    except Exception as e:  # noqa: BLE001
        return [f"{rel}: frontmatter fails to parse: {type(e).__name__}"]
    if not isinstance(data, dict):
        return [f"{rel}: frontmatter is not a mapping"]

    violations: list[str] = []
    name = data.get("name")
    if not isinstance(name, str) or not _NAME_RE.fullmatch(name):
        violations.append(f"{rel}: `name` ({name!r}) is not 1-64 lowercase letters, digits and hyphens")
    elif name != skill_md.parent.name:
        violations.append(f"{rel}: `name` ({name!r}) != directory ({skill_md.parent.name!r})")
    description = data.get("description")
    if not isinstance(description, str) or not description.strip():
        violations.append(f"{rel}: `description` is not a non-empty string as written")
    elif len(description) > _DESCRIPTION_MAX:
        violations.append(f"{rel}: `description` is {len(description)} chars (> {_DESCRIPTION_MAX} max)")
    extra = sorted(set(data) - _CONTRACT.allowed_top_level)
    if extra:
        violations.append(f"{rel}: top-level key(s) {extra} belong under `metadata`")
    if "metadata" in data and not isinstance(data["metadata"], dict):
        violations.append(f"{rel}: `metadata` is not a mapping")
    return violations


def _check_hardcoded_roots(path: Path, root: Path) -> list[str]:
    posix = path.as_posix()
    if any(posix.endswith(suffix) for suffix in _ALLOWLISTED_SUFFIXES):
        return []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    rel = path.relative_to(root.parent) if root.parent in path.parents else path
    violations: list[str] = []
    for pattern in _HARDCODED_ROOT_RES:
        if pattern.search(text):
            violations.append(f"{rel}: hardcodes an agent skill-root path ({pattern.pattern})")
    return violations


def scan(root: str) -> dict[str, list[str]]:
    """Return ``{violation_kind: [violation strings]}`` for everything under ``root``."""
    out: dict[str, list[str]] = {"frontmatter": [], "hardcoded_root": []}
    root_path = Path(root)
    if not root_path.is_dir():
        return out
    for skill_md in sorted(root_path.rglob("SKILL.md")):
        if any(part in _SKIP_DIRS for part in skill_md.parts):
            continue
        out["frontmatter"].extend(check_untransformed(skill_md, root_path))
        out["frontmatter"].extend(_check_skill_md(skill_md, root_path))

    # Scoped to scripts, not docs: a doc legitimately DOCUMENTS these paths (e.g.
    # the universal-installer's own "Supported Tools" table); the real bug pattern is a
    # SCRIPT hardcoding its own install-root default instead of using SKILL_DIR.
    for path in sorted(root_path.rglob("*")):
        if not path.is_file():
            continue
        if any(part in _SKIP_DIRS for part in path.parts):
            continue
        if path.suffix not in (".py", ".sh"):
            continue
        out["hardcoded_root"].extend(_check_hardcoded_roots(path, root_path))

    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("roots", nargs="+", help="directories to scan for SKILL.md files")
    ap.add_argument("--json", action="store_true", help="emit a JSON report")
    args = ap.parse_args(argv)

    totals: dict[str, list[str]] = {}
    for root in args.roots:
        rep = scan(root)
        for k, v in rep.items():
            totals.setdefault(k, []).extend(v)

    count = sum(len(v) for v in totals.values())
    if args.json:
        print(
            json.dumps(
                {
                    "total": count,
                    "by_kind": {k: len(v) for k, v in totals.items()},
                    "violations": totals,
                },
                indent=2,
            )
        )
    else:
        for kind, items in totals.items():
            if items:
                print(f"{kind}: {len(items)}")
                for item in items[:20]:
                    print(f"  {item}")
                if len(items) > 20:
                    print(f"  … (+{len(items) - 20} more)")
        print(f"\nTOTAL violations: {count}")

    if count:
        print(f"\nFAIL: {count} frontmatter-portability violation(s).", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
