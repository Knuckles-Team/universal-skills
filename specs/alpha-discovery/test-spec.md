# US-ALPHA-DISCOVERY — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-ALPHA-DISCOVERY-R001` | Every child row. | See each child. |
| T-002 | `US-ALPHA-DISCOVERY-R001.1` | `tests/test_alpha_discovery.py::test_step1_data_ingest` | The skill calls emerald_exchange_get_historical with period="1y". The test verifies the call and expected rows per symbol. |
| T-003 | `US-ALPHA-DISCOVERY-R001.2` | `tests/test_alpha_discovery.py::test_step2_feature_engineering` | The skill calls emerald_signals_alpha with ticker. The test verifies IC and IR values in output. |
| T-004 | `US-ALPHA-DISCOVERY-R001.3` | `tests/test_alpha_discovery.py::test_step3_regime_detection` | The skill calls emerald_signals_regime. The test verifies result is Bull/Bear/Sideways/Crisis. |
| T-005 | `US-ALPHA-DISCOVERY-R001.4` | `tests/test_alpha_discovery.py::test_step4_signal_fusion` | The skill calls emerald_signals_fuse. The test verifies one fused signal per ticker. |
| T-006 | `US-ALPHA-DISCOVERY-R001.5` | `tests/test_alpha_discovery.py::test_step5_kg_persist` | The skill calls graph_write with AlphaFactor node_type. The test verifies graph_query returns new nodes. |
| T-007 | `US-ALPHA-DISCOVERY-R002` | `tests/test_alpha_discovery.py::test_verifications_at_each_step` | The skill text contains a verify clause for each of the five steps. |
| T-008 | `US-ALPHA-DISCOVERY-R003` | Every child row. | See each child. |
| T-009 | `US-ALPHA-DISCOVERY-R003.1` | `tests/test_alpha_discovery.py::test_recovery_empty_data` | The failure recovery table has a row for empty data with concrete recovery (check spelling, shorter period). |
| T-010 | `US-ALPHA-DISCOVERY-R003.2` | `tests/test_alpha_discovery.py::test_recovery_fusion_inputs` | The failure recovery table has a row for fusion inputs with concrete recovery (re-run steps 2 and 3). |
| T-011 | `US-ALPHA-DISCOVERY-R003.3` | `tests/test_alpha_discovery.py::test_recovery_graph_write` | The failure recovery table has a row for graph_write rejected with concrete recovery (confirm MCP, correct node types). |
| T-012 | `US-ALPHA-DISCOVERY-R004` | `tests/test_alpha_discovery.py::test_declares_dag_and_offload` | The skill text contains "Execution:" with graph_orchestrate offload and DAG ordering. |
