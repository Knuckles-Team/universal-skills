# US-AUTOMATED-TEST-RUNNER requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_automated_test_runner.py`.

| ID | Requirement | Acceptance |
|---|---|---|
| `US-AUTOMATED-TEST-RUNNER-R001` | **The skill file carries YAML front matter.** Trigger: When an agent reads the skill file. Outcome: The file opens with a YAML front matter block that names the skill. Refuses: none. Caller chain: The entry point `pyproject.toml:151` exposes the package skills tree. The `install-universal` command (`pyproject.toml:145`) installs it. An agent loads the `automated-test-runner` skill by name. Shape: the skill file `universal_skills/skills/automated-test-runner/SKILL.md` and its bound test `tests/test_automated_test_runner.py::test_automated_test_runner_row_1`. Depends: none. | `tests/test_automated_test_runner.py::test_automated_test_runner_row_1` |
| `US-AUTOMATED-TEST-RUNNER-R004` | **The skill file holds substantive content.** Trigger: When an agent reads the skill file. Outcome: The skill file body holds more than one hundred characters of content. Refuses: none. Caller chain: The entry point `pyproject.toml:151` exposes the package skills tree. The `install-universal` command (`pyproject.toml:145`) installs it. An agent loads the `automated-test-runner` skill by name. Shape: the skill file `universal_skills/skills/automated-test-runner/SKILL.md` and its bound test `tests/test_automated_test_runner.py::test_automated_test_runner_row_7`. Depends: none. | `tests/test_automated_test_runner.py::test_automated_test_runner_row_7` |
