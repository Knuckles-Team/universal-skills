# US-ALPHA-DISCOVERY requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_alpha_discovery.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-ALPHA-DISCOVERY-R001` | **The workflow invokes five tool calls in DAG order.** Rows: `US-ALPHA-DISCOVERY-R001.1` to `.5`. Depends: US-ALPHA-DISCOVERY-R001.1, US-ALPHA-DISCOVERY-R001.2, US-ALPHA-DISCOVERY-R001.3, US-ALPHA-DISCOVERY-R001.4, US-ALPHA-DISCOVERY-R001.5. | Every child row. |
| `US-ALPHA-DISCOVERY-R001.1` | **Step 1: data-ingest.** Call `emerald_exchange_get_historical(symbol=..., period="1y")`. Verify that the response contains rows for every symbol requested. Depends: none. | `tests/test_alpha_discovery.py::test_step1_data_ingest` |
| `US-ALPHA-DISCOVERY-R001.2` | **Step 2: feature-engineering.** Call `emerald_signals_alpha(ticker=...)`. Verify that each factor carries IC and IR values. Depends: none. | `tests/test_alpha_discovery.py::test_step2_feature_engineering` |
| `US-ALPHA-DISCOVERY-R001.3` | **Step 3: regime-detection.** Call `emerald_signals_regime(ticker=...)`. Verify that the result is one of Bull, Bear, Sideways, or Crisis. Depends: none. | `tests/test_alpha_discovery.py::test_step3_regime_detection` |
| `US-ALPHA-DISCOVERY-R001.4` | **Step 4: signal-fusion.** Call `emerald_signals_fuse(ticker=...)`. Verify that the output has one fused signal per ticker. Depends: none. | `tests/test_alpha_discovery.py::test_step4_signal_fusion` |
| `US-ALPHA-DISCOVERY-R001.5` | **Step 5: kg-persist.** Call `graph_write(action="add_node", node_type="AlphaFactor", ...)`. Verify that a read-back returns the new AlphaFactor and TradingSignal nodes. Depends: none. | `tests/test_alpha_discovery.py::test_step5_kg_persist` |
| `US-ALPHA-DISCOVERY-R002` | **The workflow verifies output at each step.** Every step has a verification clause. Depends: none. | `tests/test_alpha_discovery.py::test_verifications_at_each_step` |
| `US-ALPHA-DISCOVERY-R003` | **The workflow has three failure recovery cases.** Rows: `US-ALPHA-DISCOVERY-R003.1` to `.3`. Depends: US-ALPHA-DISCOVERY-R003.1, US-ALPHA-DISCOVERY-R003.2, US-ALPHA-DISCOVERY-R003.3. | Every child row. |
| `US-ALPHA-DISCOVERY-R003.1` | **Recovery: empty historical data.** Check symbol spelling and re-call with a shorter period. Depends: none. | `tests/test_alpha_discovery.py::test_recovery_empty_data` |
| `US-ALPHA-DISCOVERY-R003.2` | **Recovery: fusion has too few inputs.** Re-run steps 2 and 3 for the affected ticker. Depends: none. | `tests/test_alpha_discovery.py::test_recovery_fusion_inputs` |
| `US-ALPHA-DISCOVERY-R003.3` | **Recovery: graph_write rejected.** Confirm arbora MCP responds and use correct node types. Depends: none. | `tests/test_alpha_discovery.py::test_recovery_graph_write` |
| `US-ALPHA-DISCOVERY-R004` | **The workflow declares DAG execution with arbora offload.** Depends: none. | `tests/test_alpha_discovery.py::test_declares_dag_and_offload` |
