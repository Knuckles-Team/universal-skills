# Test contract — US-SKILL-BUILDER

Governing spec: [spec.md](spec.md). The tests run the scripts of the builder in a temporary catalog. The finding test uses a stub engine.

## Row test entries

- `US-SKILL-BUILDER-R001.1`: `tests/test_skill_builder.py::test_a_scaffolded_skill_packages_and_a_faulty_one_is_named` (L2, planned).
  - Fixture: an empty catalog and one finished skill.
  - Asserts: the scaffold holds the asked folders only; the archive exists.
  - Negative: a taken name and a nested path end with exit code 1 and name the fault.
- `US-SKILL-BUILDER-R002`: `tests/test_skill_builder.py::test_a_skill_with_a_step_graph_is_refused` (L2, planned).
  - Fixture: four skills, each with one workflow part.
  - Asserts: each is refused with the name of its part.
  - Negative: a skill with no workflow part passes.
- `US-SKILL-BUILDER-R003`: `tests/test_skill_builder.py::test_a_description_without_use_when_is_refused` (L2, planned).
  - Fixture: a description of 1025 characters, one with an angle bracket and one without `Use when`.
  - Asserts: each is refused with its rule.
  - Negative: a description of 1024 characters that follows the rules passes.
- `US-SKILL-BUILDER-R004`: `tests/test_skill_builder.py::test_a_finding_is_closed_by_a_merged_commit_or_a_reason` (L2, planned).
  - Fixture: one approved proposal for each of the four actions and a stub engine.
  - Asserts: each proposal ends with a commit id or a reason; `refine` holds two receipts.
  - Negative: a change without a receipt is refused with EVOLUTION_EVIDENCE_MISSING and the proposal stays open; receipts without a gain are refused with EVOLUTION_NO_GAIN and the proposal stays open.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-SKILL-BUILDER-R001.1` | US-SKILL-BUILDER-R001.1 (a nested path is refused) | n/a: the scripts use the standard library | US-SKILL-BUILDER-R001.1 (a directory that exists is refused) | US-SKILL-BUILDER-R001.1 (a failed check writes no archive) | US-SKILL-BUILDER-R001.1 (a second scaffold is refused) | US-SKILL-BUILDER-R001.1 (64 characters) | n/a: the scripts write in the caller's checkout | n/a: the scripts store no format |
| `US-SKILL-BUILDER-R002` | US-SKILL-BUILDER-R002 (a workflow part is named) | n/a: the check reads files only | n/a: the check changes nothing | n/a: the check is whole or fails | US-SKILL-BUILDER-R002 (the same files give the same answer) | n/a: the catalog is read once | n/a: the check reads the checkout | n/a: the scripts store no format |
| `US-SKILL-BUILDER-R003` | US-SKILL-BUILDER-R003 (a description that breaks a rule is refused) | n/a: the check reads one file | n/a: the check changes nothing | n/a: the check is whole or fails | US-SKILL-BUILDER-R003 (the same text gives the same answer) | US-SKILL-BUILDER-R003 (1024 characters) | n/a: the check reads the checkout | n/a: the scripts store no format |
| `US-SKILL-BUILDER-R004` | US-SKILL-BUILDER-R004 (a proposal that is not approved starts no change) | US-SKILL-BUILDER-R004 (no engine keeps the proposal open) | US-SKILL-BUILDER-R004 (one open pull request for one proposal) | US-SKILL-BUILDER-R004 (a merged change without its record is recorded by a second try) | US-SKILL-BUILDER-R004 (the same commit is recorded once) | US-SKILL-BUILDER-R004 (at least 10 held-out prompts) | US-SKILL-BUILDER-R004 (the editor does not approve or review the change) | US-SKILL-BUILDER-R004 (a worse window files a `revert` proposal in the engine) |
