# US-ARBORA-DEVELOPMENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-ARBORA-DEVELOPMENT-R001` | Every child row. | See each child. |
| T-002 | `US-ARBORA-DEVELOPMENT-R001.1` | `tests/test_arbora_development.py::test_step1_constitution` | The skill reads `.specify/memory/constitution.md`. The test verifies the file existence check. |
| T-003 | `US-ARBORA-DEVELOPMENT-R001.2` | `tests/test_arbora_development.py::test_step2_specify` | The skill runs `speckit-specify`. The test verifies specs/<stable-id>/ files are created. |
| T-004 | `US-ARBORA-DEVELOPMENT-R001.3` | `tests/test_arbora_development.py::test_step3_clarify` | The skill resolves `[NEEDS CLARIFICATION: ...]` markers. The test verifies no markers remain. |
| T-005 | `US-ARBORA-DEVELOPMENT-R001.4` | `tests/test_arbora_development.py::test_step4_plan` | The skill creates `plan.md`. The test verifies Build contract, Production caller chain, Cross-repo seams. |
| T-006 | `US-ARBORA-DEVELOPMENT-R001.5` | `tests/test_arbora_development.py::test_step5_tasks` | The skill creates `tasks.md`. The test verifies task lines with `[ ]`, `[P]`, `[US1]`, and ROW-ID. |
| T-007 | `US-ARBORA-DEVELOPMENT-R001.6` | `tests/test_arbora_development.py::test_step6_analyze` | The skill runs `speckit-analyze`. The test verifies checklists/requirements.md is filled. |
| T-008 | `US-ARBORA-DEVELOPMENT-R001.7` | `tests/test_arbora_development.py::test_step7_land` | The skill implements and lands via PR. The test verifies Spec: trailer and PR creation. |
| T-009 | `US-ARBORA-DEVELOPMENT-R002` | `tests/test_arbora_development.py::test_no_code_without_spec` | The skill text states "Never write code for a row that is not SPECIFIED." |
| T-010 | `US-ARBORA-DEVELOPMENT-R003` | Every child row. | See each child. |
| T-011 | `US-ARBORA-DEVELOPMENT-R003.1` | `tests/test_arbora_development.py::test_recovery_no_spec` | The failure recovery table has a row for no spec directory with concrete recovery (run specify → plan → tasks). |
| T-012 | `US-ARBORA-DEVELOPMENT-R003.2` | `tests/test_arbora_development.py::test_recovery_precommit` | The failure recovery table has a row for pre-commit fail with concrete recovery (fix code, no noqa/type:ignore). |
| T-013 | `US-ARBORA-DEVELOPMENT-R003.3` | `tests/test_arbora_development.py::test_recovery_dirty` | The failure recovery table has a row for DIRTY PR with concrete recovery (merge origin/main, resolve conflicts). |
| T-014 | `US-ARBORA-DEVELOPMENT-R003.4` | `tests/test_arbora_development.py::test_recovery_not_delivered` | The failure recovery table has a row for not delivered with concrete recovery (wire entry point, bind test). |
| T-015 | `US-ARBORA-DEVELOPMENT-R004` | `tests/test_arbora_development.py::test_safe_worktree` | The skill text contains git worktree add, never git stash, never git add -A, never force-push. |
