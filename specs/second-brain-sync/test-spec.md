# US-SECOND-BRAIN-SYNC — Test specification

## Test cases

Every leaf row is bound by a test in `tests/test_second_brain_sync.py`.

- `US-SECOND-BRAIN-SYNC-R001.1` — `tests/test_second_brain_sync.py::test_second_brain_sync_row_2` (purpose and scope check).
- `US-SECOND-BRAIN-SYNC-R002` — `tests/test_second_brain_sync.py::test_second_brain_sync_row_3` (execution steps are defined).
- `US-SECOND-BRAIN-SYNC-R003` — `tests/test_second_brain_sync.py::test_second_brain_sync_row_4` (error handling is present).
- `US-SECOND-BRAIN-SYNC-R004` — `tests/test_second_brain_sync.py::test_a_contradiction_is_proposed_and_never_resolved` (planned) (the skill records a proposal, reviews it and states that nothing is resolved by itself).

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-SECOND-BRAIN-SYNC-R001.1` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SECOND-BRAIN-SYNC-R002` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SECOND-BRAIN-SYNC-R003` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SECOND-BRAIN-SYNC-R004` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | US-SECOND-BRAIN-SYNC-R004 (neither claim changes when the proposal is recorded) | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
