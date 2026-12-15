# US-SECURITY-TOOLS-SECURITY-THREAT-MODEL — Test specification

## Test cases

Every leaf row is bound by a test in `tests/test_security_tools_security_threat_model.py`.

- `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R001.1` — `tests/test_security_tools_security_threat_model.py::test_security_tools_security_threat_model_row_2` (purpose and scope check).
- `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R002` — `tests/test_security_tools_security_threat_model.py::test_security_tools_security_threat_model_row_3` (execution steps are defined).
- `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R003` — `tests/test_security_tools_security_threat_model.py::test_security_tools_security_threat_model_row_4` (error handling is present).

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R001.1` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R002` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R003` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
