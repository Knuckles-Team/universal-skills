# US-AGENT-BROWSER — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `US-AGENT-BROWSER-R001` | Every child row. | See each child. |
| T-002 | `US-AGENT-BROWSER-R001.1` | `tests/test_agent_browser.py::test_step1_bootstrap` | The skill text invokes bootstrap.sh. The test verifies bootstrap.sh is referenced and agent-browser --help is documented. |
| T-003 | `US-AGENT-BROWSER-R001.2` | `tests/test_agent_browser.py::test_step2_reset` | The skill invokes agent-browser close --all. The test verifies the daemon reset pattern. |
| T-004 | `US-AGENT-BROWSER-R001.3` | `tests/test_agent_browser.py::test_step3_navigate` | The skill invokes agent-browser open and wait. The test verifies navigation commands. |
| T-005 | `US-AGENT-BROWSER-R001.4` | `tests/test_agent_browser.py::test_step4_snapshot` | The skill invokes agent-browser snapshot -i. The test verifies interactive refs pattern. |
| T-006 | `US-AGENT-BROWSER-R001.5` | `tests/test_agent_browser.py::test_step5_interact` | The skill invokes agent-browser fill and click with refs. The test verifies interaction commands. |
| T-007 | `US-AGENT-BROWSER-R001.6` | `tests/test_agent_browser.py::test_step6_capture` | The skill invokes agent-browser screenshot or get text. The test verifies capture commands. |
| T-008 | `US-AGENT-BROWSER-R002` | `tests/test_agent_browser.py::test_security_boundaries` | The skill text contains TLS, sandbox, and credential isolation policies. |
| T-009 | `US-AGENT-BROWSER-R003` | `tests/test_agent_browser.py::test_daemon_hygiene` | The skill text contains close --all and warns against pkill -f. |
| T-010 | `US-AGENT-BROWSER-R004` | Every child row. | See each child. |
| T-011 | `US-AGENT-BROWSER-R004.1` | `tests/test_agent_browser.py::test_recovery_command_not_found` | The failure recovery table has a row for command not found with recovery (run bootstrap.sh). |
| T-012 | `US-AGENT-BROWSER-R004.2` | `tests/test_agent_browser.py::test_recovery_multiple_targets` | The failure recovery table has a row for multiple targets error with recovery (close --all). |
| T-013 | `US-AGENT-BROWSER-R004.3` | `tests/test_agent_browser.py::test_recovery_unknown_ref` | The failure recovery table has a row for unknown ref with recovery (re-snapshot, use new refs). |
| T-014 | `US-AGENT-BROWSER-R004.4` | `tests/test_agent_browser.py::test_recovery_exit_144` | The failure recovery table has a row for exit 144 with recovery (never use pkill -f). |
