# US-CODE-WALKTHROUGH requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_code_walkthrough.py`.

| ID | Requirement | Acceptance |
|---|---|---|
| `US-CODE-WALKTHROUGH-R001` | **The skill file carries YAML front matter.** Trigger: When an agent reads the skill file. Outcome: The file opens with a YAML front matter block that names the skill. Refuses: none. Caller chain: The entry point `pyproject.toml:151` exposes the package skills tree. The `install-universal` command (`pyproject.toml:145`) installs it. An agent loads the `code-walkthrough` skill by name. Shape: the skill file `universal_skills/skills/code-walkthrough/SKILL.md` and its bound test `tests/test_code_walkthrough.py::test_code_walkthrough_row_1`. Depends: none. | `tests/test_code_walkthrough.py::test_code_walkthrough_row_1` |
| `US-CODE-WALKTHROUGH-R003` | **The skill file handles errors.** Trigger: When an agent reads the skill file. Outcome: The file discusses failing, retrying, errors, checks, verification or confirmation. Refuses: none. Caller chain: The entry point `pyproject.toml:151` exposes the package skills tree. The `install-universal` command (`pyproject.toml:145`) installs it. An agent loads the `code-walkthrough` skill by name. Shape: the skill file `universal_skills/skills/code-walkthrough/SKILL.md` and its bound test `tests/test_code_walkthrough.py::test_code_walkthrough_row_4`. Depends: none. | `tests/test_code_walkthrough.py::test_code_walkthrough_row_4` |
