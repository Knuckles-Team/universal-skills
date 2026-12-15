# US-AUTOMATED-TEST-RUNNER — Test specification

## Test cases

Every leaf row is bound by a test in `tests/test_automated_test_runner.py`.

- `US-AUTOMATED-TEST-RUNNER-R001` — `tests/test_automated_test_runner.py::test_automated_test_runner_row_1` (frontmatter validation).
- `US-AUTOMATED-TEST-RUNNER-R004` — `tests/test_automated_test_runner.py::test_automated_test_runner_row_7` (content completeness check).

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-AUTOMATED-TEST-RUNNER-R001` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-AUTOMATED-TEST-RUNNER-R004` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
