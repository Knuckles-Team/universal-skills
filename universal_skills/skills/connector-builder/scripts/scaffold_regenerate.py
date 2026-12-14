"""Regenerate an owned connector repository from its brief (US-CONNECTOR-BUILDER-R020.18/19).

    python3 scaffold_connector.py --brief brief.yml --regenerate /path/to/existing/<fleet>

The plain `--brief` mode refuses a name the organization already holds. Regeneration is
the mode for a repository the organization holds and the brief generated: it renders the
whole tree again and writes it into the existing checkout.

* Generated files are refreshed to the rendered text; a repeat run writes identical bytes.
* The generator owns only the rows it generates (US-CONNECTOR-BUILDER-R020.19). In every
  `specs/` file the rows the brief renders are refreshed in place and every other row —
  one filed by hand after generation — is kept, at its place after the row it followed.
  A regeneration never drops a row.
* A file an earlier generation wrote and this one no longer renders is removed; the files it
  wrote are listed in `connector/generated.json`, so a hand-filed file is never removed (R036).
* A `data-model.md` filed by hand before any generation listed it is left as filed (R037).
* A section the generator does not render (a hand-filed `## ` heading and its lines) is kept
  whole after the generated text.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import scaffold_brief
from scaffold_brief import BriefError

#: A row line and its key: a requirement or failure-mode table row (`| `ID` |`), a test-spec row
#: (`| T-001 | `ID` |`) and a task (`- [ ] T001 ID`). A test or task carries the row it binds in
#: its key, so a hand-filed row that reuses a number is a different row, never an overwrite.
_ROW = (
    re.compile(r"^\| (`[^`]+`) \|"),
    re.compile(r"^\| (T-\d+ \| `[^`]+`) \|"),
    re.compile(r"^- \[.\] (T\d+ \S+) "),
    re.compile(r"^- (`[^`]+`)(?=[: (—])"),
)


def _key(line: str) -> str | None:
    for shape, pattern in enumerate(_ROW):
        found = pattern.match(line)
        if found:
            return f"{shape}:{found.group(1)}"
    return None


def merge_rows(existing: str, generated: str) -> str:
    """`generated` with every row of `existing` it does not render kept after the row it followed."""
    owned = {key for line in generated.splitlines() if (key := _key(line))}
    after: dict[str | None, list[str]] = {}
    anchor: str | None = None
    generated_headings = set(_sections(generated))
    heading: str | None = None
    for line in existing.splitlines():
        if line.startswith("## "):
            heading = line
        if heading is not None and heading not in generated_headings:
            continue  # a section the generator does not render is kept whole below
        key = _key(line)
        if key is None:
            continue
        if key in owned:
            anchor = key
        else:
            after.setdefault(anchor, []).append(line)
    leading = after.pop(None, [])
    result: list[str] = []
    for line in generated.splitlines():
        key = _key(line)
        if key is not None:
            result += leading
            leading = []
        result.append(line)
        if key is not None:
            result += after.pop(key, [])
    if leading:
        after[None] = leading
    # A kept row whose anchor the new rendering no longer holds goes after the last row of its file.
    leftovers = [row for rows in after.values() for row in rows]
    if leftovers:
        last = max((i for i, line in enumerate(result) if _key(line)), default=len(result) - 1)
        result[last + 1 : last + 1] = leftovers
    result += _foreign_sections(existing, generated)
    return "\n".join(result) + "\n"


def _sections(text: str) -> dict[str, list[str]]:
    """The `## ` sections of a document by heading, each with its lines."""
    out: dict[str, list[str]] = {}
    heading: str | None = None
    for line in text.splitlines():
        if line.startswith("## "):
            heading = line
            out[heading] = []
        if heading is not None:
            out[heading].append(line)
    return out


def _foreign_sections(existing: str, generated: str) -> list[str]:
    """Whole sections the document holds and the generator never renders (a hand-filed
    `## Row test entries`, say) are kept after the generated text, unchanged."""
    held = _sections(generated)
    kept: list[str] = []
    for heading, lines in _sections(existing).items():
        if heading not in held:
            while lines and not lines[-1].strip():
                lines.pop()
            kept += ["", *lines]
    return kept


def _require_held(fleet: str, repo: Path) -> None:
    """The one check regeneration keeps from the name step: the target is a checkout of a
    repository the organization holds. The name is the repository's own, so a taken name is
    the expected answer; a free name or a lookup that cannot complete refuses."""
    pyproject = repo / "pyproject.toml"
    if not pyproject.is_file() or f'name = "{fleet}"' not in pyproject.read_text(encoding="utf-8"):
        raise BriefError("REGENERATE_TARGET", f"{repo} is not a checkout of {fleet}: its pyproject.toml does not name it")
    found = scaffold_brief._probe(scaffold_brief.ORG_URL.format(fleet=fleet))
    if found == "offline":
        raise BriefError("NAME_LOOKUP_OFFLINE", "the lookup on the organization repositories cannot complete; refusing to guess")
    if found != "taken":
        raise BriefError(
            "REGENERATE_NOT_HELD",
            f"{fleet} is not held on the organization repositories: generate it with --brief alone",
        )


def _brief_of(brief_path: Path | None, repo: Path) -> dict[str, Any]:
    """The brief to render: the one named, else the brief the repository commits."""
    path = brief_path or repo / scaffold_brief.BRIEF_PATH
    if not path.is_file():
        raise BriefError("REGENERATE_NO_BRIEF", f"{path} does not exist: a generated repository commits its brief at {scaffold_brief.BRIEF_PATH}")
    return scaffold_brief.load(path)


def check_regenerate(repo: Path, catalog: Path | None = None) -> None:
    """Refuse a repository whose tree is not what its committed brief renders (US-CONNECTOR-BUILDER-R023)."""
    brief = _brief_of(None, repo)
    drifted = []
    for rel, text in scaffold_brief.tree(brief, catalog, None, regenerate=True).items():
        path = repo / rel
        held = path.read_text(encoding="utf-8") if path.is_file() else None
        wanted = merge_rows(held, text) if held is not None and rel.startswith("specs/") else text
        if held != wanted:
            drifted.append(rel)
    if drifted:
        raise BriefError("REGENERATE_DRIFT", f"{repo}: regenerating from {scaffold_brief.BRIEF_PATH} changes: " + ", ".join(drifted))


def _tracked(repo: Path) -> set[str]:
    """The paths an earlier generation listed in the manifest (empty without one)."""
    manifest = repo / scaffold_brief.MANIFEST_PATH
    try:
        return set(json.loads(manifest.read_text(encoding="utf-8"))) if manifest.is_file() else set()
    except ValueError:
        return set()


def _stale(repo: Path, files: dict[str, str]) -> list[str]:
    """The files an earlier generation wrote (its manifest) that this one no longer renders.

    Only a path the manifest lists is ever removed, so a hand-filed file is safe; the spec files are
    never removed, since they carry hand-filed rows (R020.19). A repository with no manifest yet
    has nothing tracked: this run writes it."""
    manifest = repo / scaffold_brief.MANIFEST_PATH
    if not manifest.is_file():
        return []
    try:
        listed = json.loads(manifest.read_text(encoding="utf-8"))
    except ValueError:
        raise BriefError("REGENERATE_MANIFEST", f"{manifest} is not a JSON list of paths") from None
    return sorted(rel for rel in listed if rel not in files and not rel.startswith("specs/") and (repo / rel).is_file())


def regenerate(brief_path: Path | None, repo: Path, catalog: Path | None = None) -> tuple[str, list[Path]]:
    """Render the brief's tree into the existing checkout; return the files that changed.

    Without `brief_path` the brief is the one the repository commits (R023); the rendered
    tree always rewrites that committed copy from the brief it used."""
    brief: dict[str, Any] = _brief_of(brief_path, repo)
    fleet = str(brief["name"]) + "-connector"
    _require_held(fleet, repo)
    files = scaffold_brief.tree(brief, catalog, None, regenerate=True)
    changed: list[Path] = []
    for rel in _stale(repo, files):
        (repo / rel).unlink()
        changed.append(repo / rel)
        parent = (repo / rel).parent
        while parent != repo and parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent
    tracked = _tracked(repo)
    held = {rel for rel in files if rel.endswith("/data-model.md") and (repo / rel).is_file() and rel not in tracked}
    files[scaffold_brief.MANIFEST_PATH] = json.dumps(sorted(set(json.loads(files[scaffold_brief.MANIFEST_PATH])) - held), indent=2) + "\n"
    for rel, text in files.items():
        path = repo / rel
        if rel in held:
            continue  # a data model filed by hand before the generator wrote one stays as filed
        if rel.startswith("specs/") and path.is_file():
            text = merge_rows(path.read_text(encoding="utf-8"), text)
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        changed.append(path)
    return fleet, changed
