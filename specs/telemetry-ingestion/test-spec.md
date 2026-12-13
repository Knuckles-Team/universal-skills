# US-TELEMETRY-INGESTION — Test contract

Each test reads the committed workflow folder or runs a pure check over the
compiled steps. None reaches the trace service, the KG or a browser.

| Test ID | Requirement | Level | Setup and input | Expected observation |
|---|---|---|---|---|
| T-001 | US-TELEMETRY-INGESTION-R001 | Unit | `universal_skills/skills/telemetry-ingestion/SKILL.md` | `test_telemetry_ingestion_row_1` finds the portable frontmatter of the workflow. |
| T-002 | US-TELEMETRY-INGESTION-R001.1 | Unit | the skill text | `test_telemetry_ingestion_row_2` finds the purpose and scope the intake step binds. |
| T-003 | US-TELEMETRY-INGESTION-R001.2 | Unit | `skill.spec.yml` and the skill steps | `test_aggregate_step_names_its_metrics_tools` (planned) finds the metrics tools the aggregate step names. |
| T-004 | US-TELEMETRY-INGESTION-R001.3 | Unit | `skill.spec.yml` and the skill steps | `test_ingest_step_names_its_node_kinds` (planned) finds the node kinds the ingest step names. |
| T-005 | US-TELEMETRY-INGESTION-R001.4 | Unit | `skill.spec.yml` and the skill steps | `test_persist_step_names_its_write_tool` (planned) finds the write tool the persist step names. |
| T-006 | US-TELEMETRY-INGESTION-R002 | Unit | the skill text | `test_telemetry_ingestion_row_3` finds the defined execution steps the node kinds bind. |
| T-007 | US-TELEMETRY-INGESTION-R003 | Unit | the skill text and its recovery table | `test_telemetry_ingestion_row_4` finds the error-handling language and the declared recoveries. |
| T-008 | US-TELEMETRY-INGESTION-R004 | Unit | the skill steps and `skill.spec.yml` | `test_feedback_signals_ingest_as_typed_nodes_linked_to_traces` (planned) finds the feedback step, its node kind and its trace link. |
| T-009 | US-TELEMETRY-INGESTION-R005 | Unit | the feedback step text | `test_intake_strips_private_fields_and_collapses_duplicates` (planned) finds the filter lines and the duplicate collapse. |
| T-010 | US-TELEMETRY-INGESTION-R006 | Integration | the committed workflow folder | `test_the_ingestion_journey_reads_the_workflow` (planned) walks the step order, the feedback step, the filter and the recovery table. |

## Negative and boundary cases

- A trace window the service refuses answers `TRACE_WINDOW_INVALID`; the
  workflow retries with a corrected window and never writes a half fetch.
- A signal that cannot be filtered refuses `FEEDBACK_SIGNAL_UNFILTERABLE`
  and stores nothing.
- A duplicate signal for the same trace collapses into the one node instead
  of writing a second record.
- No traces found reports and exits; no node is written.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `US-TELEMETRY-INGESTION-R001` | n/a: an unreadable skill folder fails the journey before any step runs (US-TELEMETRY-INGESTION-R006) | n/a: the specialist agents are the workflow's own; each names its tools | n/a: the workflow runs its steps in dependency order | n/a: a failed step stops the run and stores nothing | n/a: a repeated run re-fetches the same window | n/a: the run is bounded by the trace window | n/a: the workflow holds no credential; the agents run as the verified caller | n/a: retiring the folder retires the workflow |
| `US-TELEMETRY-INGESTION-R001.1` | n/a: a bad window answers TRACE_WINDOW_INVALID and the step retries with a corrected one | n/a: the trace service is external; an unreachable one stops the fetch and reports | n/a: one fetch per run | n/a: a failed fetch stores nothing | n/a: re-fetching the corrected window answers the same list | n/a: the window bounds the fetch | n/a: the fetch runs as the verified caller | n/a: the step text is committed content |
| `US-TELEMETRY-INGESTION-R001.2` | n/a: an aggregate over an empty list answers METRICS_INPUT_INVALID and stops | n/a: the metrics tools belong to the trace service | n/a: one aggregate per run | n/a: a failed aggregate stores nothing | n/a: re-running the aggregate answers the same values | n/a: the window bounds the aggregate | n/a: the aggregate runs as the verified caller | n/a: the step text is committed content |
| `US-TELEMETRY-INGESTION-R001.3` | n/a: Cypher for a missing node answers KG_WRITE_INPUT_INVALID; the step creates the node first | n/a: `kg_write` and `graph_query` are the KG's tools | n/a: one ingest per run | n/a: a failed ingest stores nothing | n/a: a repeated ingest answers the same nodes | n/a: the ingest is bounded by the trace count | n/a: the write runs as the verified caller | n/a: the node kinds are committed content |
| `US-TELEMETRY-INGESTION-R001.4` | n/a: an untyped write answers GRAPH_WRITE_INPUT_INVALID; the step retries with the input the tool names | n/a: `graph_write` is the KG's tool | n/a: one write per run | n/a: a failed write stores nothing | n/a: a repeated write is idempotent on the same records | n/a: the write is bounded by the trace count | n/a: the write runs as the verified caller | n/a: the persist step is committed content |
| `US-TELEMETRY-INGESTION-R002` | n/a: a node without its outcome fields fails the lookup check | n/a: the node kinds are the KG's ontology | n/a: one ingest per run | n/a: a failed ingest stores nothing | n/a: a repeated ingest answers the same nodes | n/a: the ingest is bounded by the trace count | n/a: the nodes answer the verified caller | n/a: the node kinds are committed content |
| `US-TELEMETRY-INGESTION-R003` | n/a: an undeclared recovery fails the journey before the run (US-TELEMETRY-INGESTION-R006) | n/a: the recoveries name the workflow's own tools | n/a: one recovery per step | n/a: a failed retry stops the run and stores nothing | n/a: a repeated retry follows the declared path | n/a: the retry count is bounded by the declared recovery | n/a: the recoveries run as the verified caller | n/a: the recovery table is committed content |
| `US-TELEMETRY-INGESTION-R004` | n/a: an unreadable signal answers FEEDBACK_SIGNAL_UNREADABLE and stores nothing | n/a: the feedback signals come from the trace service; an unreadable source stops the intake | n/a: one intake per run | n/a: a failed intake stores nothing | n/a: a repeated intake answers the same nodes | n/a: the intake is bounded by the trace window | n/a: the intake runs as the verified caller | n/a: the step text is committed content |
| `US-TELEMETRY-INGESTION-R005` | n/a: an unfilterable signal answers FEEDBACK_SIGNAL_UNFILTERABLE and stores nothing | n/a: the filter is the step's own logic | n/a: duplicates collapse per trace, order-independent | n/a: a refused signal stores nothing | n/a: a repeated intake collapses to the same single node | n/a: the filter is bounded by the signal count | n/a: private fields never leave the intake step | n/a: the filter lines are committed content |
| `US-TELEMETRY-INGESTION-R006` | n/a: the journey reads committed files only | n/a: the journey needs no trace service and no KG | n/a: one journey, sequential reads | n/a: the journey asserts the file state after each read | n/a: a repeated journey answers the same reads | n/a: the journey runs inside the test budget | n/a: the journey holds no credential | n/a: deleting the journey retires the proof, not the workflow |

## Quality and release proof

`uv run --frozen --no-sync pytest tests/test_telemetry_ingestion.py -q` and the
repository gates: `uvx pre-commit run --all-files`, which include the atomicity,
frontmatter, catalog, compile and full-suite hooks.
