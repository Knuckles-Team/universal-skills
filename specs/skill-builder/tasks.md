# Tasks — US-SKILL-BUILDER

Governing spec: [spec.md](spec.md). Each task closes one row.

- [ ] T001 [US1] US-SKILL-BUILDER-R001 One skill has one purpose and one primary capability (rollup). Deliver through its child.
- [ ] T002 [US1] US-SKILL-BUILDER-R001.1 The builder scaffolds one skill and packages only a valid one.
  - Files: `universal_skills/skills/skill-builder/scripts/init_skill.py`, `universal_skills/skills/skill-builder/scripts/package_skill.py`, `tests/test_skill_builder.py`.
  - Refusal triggers: n/a: the row declares no refusal code; the scripts end with exit code 1 and a text.
  - Limits: a name of at most 64 characters.
  - Out of scope: writing the procedure of the skill.
  - Accept: `uv run pytest tests/test_skill_builder.py`.
- [ ] T003 [US1] US-SKILL-BUILDER-R002 A skill holds no workflow parts.
  - Files: `scripts/check_atomicity.py`, `universal_skills/skills/skill-builder/scripts/package_skill.py`, `tests/test_skill_builder.py`.
  - Refusal triggers: n/a: the row declares no refusal code; the check ends with exit code 1 and a text.
  - Limits: every skill of the catalog in one run.
  - Out of scope: workflow skills.
  - Accept: `uv run pytest tests/test_skill_builder.py`.
- [ ] T004 [US1] US-SKILL-BUILDER-R003 The description states what the skill does and when to use it.
  - Files: `universal_skills/skills/skill-builder/scripts/package_skill.py`, `tests/test_skill_builder.py`.
  - Refusal triggers: n/a: the row declares no refusal code; the packager ends with exit code 1 and a text.
  - Limits: 1024 characters.
  - Out of scope: ranking descriptions in the catalog search.
  - Accept: `uv run pytest tests/test_skill_builder.py`.
- [ ] T005 [US2] US-SKILL-BUILDER-R004 An approved skill finding is one reviewed change, and its landing closes the finding.
  - Files: `universal_skills/skills/skill-builder/SKILL.md`, `universal_skills/skills/skill-builder/skill.spec.yml`, `tests/test_skill_builder.py`.
  - Refusal triggers: EVOLUTION_EVIDENCE_MISSING: a receipt or a gate verdict is missing on the proposal; EVOLUTION_NO_GAIN: the gain on the held-out prompts is not above zero. The engine raises both.
  - Limits: one proposal for one pull request; at least 10 held-out prompts for each skill.
  - Out of scope: finding the friction, approving the proposal and computing the gain, which the engine and the approver do.
  - Accept: `uv run pytest tests/test_skill_builder.py`.
