# US-AGENT-BROWSER — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-AGENT-BROWSER-R001.1 Step 1: bootstrap. Prove with `test_step1_bootstrap`.
- [ ] T002 US-AGENT-BROWSER-R001.2 Step 2: reset daemon. Prove with `test_step2_reset`.
- [ ] T003 US-AGENT-BROWSER-R001.3 Step 3: navigate. Prove with `test_step3_navigate`.
- [ ] T004 US-AGENT-BROWSER-R001.4 Step 4: snapshot. Prove with `test_step4_snapshot`.
- [ ] T005 US-AGENT-BROWSER-R001.5 Step 5: interact. Prove with `test_step5_interact`.
- [ ] T006 US-AGENT-BROWSER-R001.6 Step 6: capture. Prove with `test_step6_capture`.
- [ ] T007 US-AGENT-BROWSER-R001 The skill invokes agent-browser with navigation, snapshot, interaction, and capture commands. Holds when its child rows hold.
- [ ] T008 US-AGENT-BROWSER-R002 The skill enforces security boundaries: TLS, sandbox, credential isolation. Prove with `test_security_boundaries`.
- [ ] T009 US-AGENT-BROWSER-R003 The skill declares daemon hygiene: close --all, no pkill -f. Prove with `test_daemon_hygiene`.
- [ ] T010 US-AGENT-BROWSER-R004.1 Recovery: command not found. Prove with `test_recovery_command_not_found`.
- [ ] T011 US-AGENT-BROWSER-R004.2 Recovery: Multiple targets error. Prove with `test_recovery_multiple_targets`.
- [ ] T012 US-AGENT-BROWSER-R004.3 Recovery: unknown ref. Prove with `test_recovery_unknown_ref`.
- [ ] T013 US-AGENT-BROWSER-R004.4 Recovery: exit 144. Prove with `test_recovery_exit_144`.
- [ ] T014 US-AGENT-BROWSER-R004 The skill has four failure recovery cases. Holds when its child rows hold.
