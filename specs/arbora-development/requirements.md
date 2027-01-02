# US-ARBORA-DEVELOPMENT requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_arbora_development.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-ARBORA-DEVELOPMENT-R001` | **The skill follows the seven-step Spec-driven flow.** Rows: `US-ARBORA-DEVELOPMENT-R001.1` to `.7`. Depends: US-ARBORA-DEVELOPMENT-R001.1, US-ARBORA-DEVELOPMENT-R001.2, US-ARBORA-DEVELOPMENT-R001.3, US-ARBORA-DEVELOPMENT-R001.4, US-ARBORA-DEVELOPMENT-R001.5, US-ARBORA-DEVELOPMENT-R001.6, US-ARBORA-DEVELOPMENT-R001.7. | Every child row. |
| `US-ARBORA-DEVELOPMENT-R001.1` | **Step 1: Read constitution.** Read `.specify/memory/constitution.md`. Verify that the file exists. Depends: none. | `tests/test_arbora_development.py::test_step1_constitution` |
| `US-ARBORA-DEVELOPMENT-R001.2` | **Step 2: Specify.** Run `speckit-specify` to write `specs/<stable-id>/spec.md` and `requirements.md`. Verify that the spec files exist. Depends: none. | `tests/test_arbora_development.py::test_step2_specify` |
| `US-ARBORA-DEVELOPMENT-R001.3` | **Step 3: Clarify.** Resolve every `[NEEDS CLARIFICATION: ...]` marker. Verify that no markers remain. Depends: none. | `tests/test_arbora_development.py::test_step3_clarify` |
| `US-ARBORA-DEVELOPMENT-R001.4` | **Step 4: Plan.** Create `plan.md` with Build contract, Production caller chain, Cross-repo seams. Verify that all three sections exist. Depends: none. | `tests/test_arbora_development.py::test_step4_plan` |
| `US-ARBORA-DEVELOPMENT-R001.5` | **Step 5: Tasks.** Create `tasks.md` with `- [ ] T001 [P] [US1] <ROW-ID> ...` lines. Verify that task lines exist. Depends: none. | `tests/test_arbora_development.py::test_step5_tasks` |
| `US-ARBORA-DEVELOPMENT-R001.6` | **Step 6: Analyze.** Run `speckit-analyze` to fix gaps and fill checklists. Verify that checklists/requirements.md is filled. Depends: none. | `tests/test_arbora_development.py::test_step6_analyze` |
| `US-ARBORA-DEVELOPMENT-R001.7` | **Step 7: Implement/Land.** Run `speckit-implement` or `sdd-full-lifecycle`. Verify that the worktree PR was opened and the Spec: trailer is present. Depends: none. | `tests/test_arbora_development.py::test_step7_land` |
| `US-ARBORA-DEVELOPMENT-R002` | **The skill enforces "no code without spec".** Depends: none. | `tests/test_arbora_development.py::test_no_code_without_spec` |
| `US-ARBORA-DEVELOPMENT-R003` | **The skill has four failure recovery cases.** Rows: `US-ARBORA-DEVELOPMENT-R003.1` to `.4`. Depends: US-ARBORA-DEVELOPMENT-R003.1, US-ARBORA-DEVELOPMENT-R003.2, US-ARBORA-DEVELOPMENT-R003.3, US-ARBORA-DEVELOPMENT-R003.4. | Every child row. |
| `US-ARBORA-DEVELOPMENT-R003.1` | **Recovery: no spec directory.** Stop coding and run speckit-specify, then plan, then tasks. Depends: none. | `tests/test_arbora_development.py::test_recovery_no_spec` |
| `US-ARBORA-DEVELOPMENT-R003.2` | **Recovery: pre-commit fails.** Fix the code without noqa/type:ignore and re-run pre-commit. Depends: none. | `tests/test_arbora_development.py::test_recovery_precommit` |
| `US-ARBORA-DEVELOPMENT-R003.3` | **Recovery: PR goes DIRTY.** Merge origin/main, resolve conflicts additively, push. Depends: none. | `tests/test_arbora_development.py::test_recovery_dirty` |
| `US-ARBORA-DEVELOPMENT-R003.4` | **Recovery: row not delivered after merge.** Wire the row to its entry point, bind the test, push follow-up. Depends: none. | `tests/test_arbora_development.py::test_recovery_not_delivered` |
| `US-ARBORA-DEVELOPMENT-R004` | **The skill enforces safe worktree practices.** Depends: none. | `tests/test_arbora_development.py::test_safe_worktree` |
