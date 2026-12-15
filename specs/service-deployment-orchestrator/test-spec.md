# US-SERVICE-DEPLOYMENT-ORCHESTRATOR — Test specification

## Test cases

Every leaf row is bound by a test in `tests/test_service_deployment_orchestrator.py`.

- `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R001.1` — `tests/test_service_deployment_orchestrator.py::test_service_deployment_orchestrator_row_2` (purpose and scope check).
- `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R002` — `tests/test_service_deployment_orchestrator.py::test_service_deployment_orchestrator_row_3` (execution steps are defined).
- `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R003` — `tests/test_service_deployment_orchestrator.py::test_service_deployment_orchestrator_row_4` (error handling is present).
- `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R004` — `tests/test_service_deployment_orchestrator.py::test_service_deployment_orchestrator_row_5` (input/output contracts documented).

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R001.1` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R002` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R003` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
| `US-SERVICE-DEPLOYMENT-ORCHESTRATOR-R004` | n/a: the test reads a static skill file; it passes no input | n/a: the test loads one file; it names no dependency | n/a: the test performs a single read; it runs no concurrent work | n/a: the assertion is all-or-nothing on one file read | n/a: rerunning the test re-reads the same file | n/a: the test sets no timeout or size limit | n/a: the test performs no privileged operation | n/a: the test writes no state to migrate or roll back |
