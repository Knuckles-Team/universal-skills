# US-AGENT-SPAWNER — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

- [ ] T001 US-AGENT-SPAWNER-R001.1 Step 1: bootstrap. Prove with `test_step1_help`.
- [ ] T002 US-AGENT-SPAWNER-R001.2 Step 2: spawn with bounded prompt. Prove with `test_step2_spawn`.
- [ ] T003 US-AGENT-SPAWNER-R001.3 Step 3: spawn with specific provider and model. Prove with `test_step3_provider`.
- [ ] T004 US-AGENT-SPAWNER-R001 The skill invokes spawn_agent.py with bounded prompts and AgentConfig. Holds when its child rows hold.
- [ ] T005 US-AGENT-SPAWNER-R002 The skill enforces security boundaries. Prove with `test_security_boundaries`.
- [ ] T006 US-AGENT-SPAWNER-R003.1 Recovery: unknown provider or model. Prove with `test_recovery_unknown_model`.
- [ ] T007 US-AGENT-SPAWNER-R003.2 Recovery: unrecognized argument. Prove with `test_recovery_unrecognized_arg`.
- [ ] T008 US-AGENT-SPAWNER-R003.3 Recovery: no MCP tools. Prove with `test_recovery_no_mcp`.
- [ ] T009 US-AGENT-SPAWNER-R003 The skill has three failure recovery cases. Holds when its child rows hold.
