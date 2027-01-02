# US-AGENT-BROWSER requirements

Governing spec: [spec.md](spec.md). Every row has a bound test in `tests/test_agent_browser.py`.

| ID | Requirement | Verification |
|---|---|---|
| `US-AGENT-BROWSER-R001` | **The skill invokes agent-browser with navigation, snapshot, interaction, and capture commands.** Rows: `US-AGENT-BROWSER-R001.1` to `.6`. Depends: US-AGENT-BROWSER-R001.1, US-AGENT-BROWSER-R001.2, US-AGENT-BROWSER-R001.3, US-AGENT-BROWSER-R001.4, US-AGENT-BROWSER-R001.5, US-AGENT-BROWSER-R001.6. | Every child row. |
| `US-AGENT-BROWSER-R001.1` | **Step 1: bootstrap.** Run `bash <skill-dir>/bootstrap.sh`. Verify that `agent-browser --help` prints usage and exits 0. Depends: none. | `tests/test_agent_browser.py::test_step1_bootstrap` |
| `US-AGENT-BROWSER-R001.2` | **Step 2: reset daemon.** Run `agent-browser close --all`. Verify that the next open starts without "Multiple targets" error. Depends: none. | `tests/test_agent_browser.py::test_step2_reset` |
| `US-AGENT-BROWSER-R001.3` | **Step 3: navigate.** Run `agent-browser open <url>` and `agent-browser wait --load networkidle`. Verify that `agent-browser get url` returns the expected URL. Depends: none. | `tests/test_agent_browser.py::test_step3_navigate` |
| `US-AGENT-BROWSER-R001.4` | **Step 4: snapshot.** Run `agent-browser snapshot -i`. Verify that the output lists `@e` refs for elements. Depends: none. | `tests/test_agent_browser.py::test_step4_snapshot` |
| `US-AGENT-BROWSER-R001.5` | **Step 5: interact.** Run `agent-browser fill @e1 "text"` and `agent-browser click @e3`. Verify that a fresh snapshot shows changed page state. Depends: none. | `tests/test_agent_browser.py::test_step5_interact` |
| `US-AGENT-BROWSER-R001.6` | **Step 6: capture.** Run `agent-browser screenshot` or `agent-browser get text @e1`. Verify that the output file exists or the text matches. Depends: none. | `tests/test_agent_browser.py::test_step6_capture` |
| `US-AGENT-BROWSER-R002` | **The skill enforces security boundaries: TLS, sandbox, credential isolation.** Depends: none. | `tests/test_agent_browser.py::test_security_boundaries` |
| `US-AGENT-BROWSER-R003` | **The skill declares daemon hygiene: close --all, no pkill -f.** Depends: none. | `tests/test_agent_browser.py::test_daemon_hygiene` |
| `US-AGENT-BROWSER-R004` | **The skill has four failure recovery cases.** Rows: `US-AGENT-BROWSER-R004.1` to `.4`. Depends: US-AGENT-BROWSER-R004.1, US-AGENT-BROWSER-R004.2, US-AGENT-BROWSER-R004.3, US-AGENT-BROWSER-R004.4. | Every child row. |
| `US-AGENT-BROWSER-R004.1` | **Recovery: command not found.** Run bootstrap.sh from the skill folder. Depends: none. | `tests/test_agent_browser.py::test_recovery_command_not_found` |
| `US-AGENT-BROWSER-R004.2` | **Recovery: Multiple targets error.** Run agent-browser close --all. Depends: none. | `tests/test_agent_browser.py::test_recovery_multiple_targets` |
| `US-AGENT-BROWSER-R004.3` | **Recovery: unknown ref.** Run agent-browser snapshot -i again and use new refs. Depends: none. | `tests/test_agent_browser.py::test_recovery_unknown_ref` |
| `US-AGENT-BROWSER-R004.4` | **Recovery: exit 144.** Never use pkill -f agent-browser. Use close --all. Depends: none. | `tests/test_agent_browser.py::test_recovery_exit_144` |
