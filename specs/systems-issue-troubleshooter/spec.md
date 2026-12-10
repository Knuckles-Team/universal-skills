# US-SYSTEMS-ISSUE-TROUBLESHOOTER — Inspect logs, find zombie/hung processes, disk shortages, and remediate

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/systems-issue-troubleshooter/`
Part: skills.library — Skill library
Depends-on: discovery-agent, deployer-agent, verifier-agent, dns-configurator (specialist agents with tools).
Code: `tests/test_systems_issue_troubleshooter.py`

## User Scanners & Testing

### User Story 1 - Inspect logs, find processes, check disk, and remediate (Priority: P1)

An infrastructure operator needs to inspect logs, find zombie/hung processes, disk space shortages, or corruptions, and remediate using Systems Manager tools: tun_tm_system, tun_tm_hosts, pt_stack, cnt_cm_compose_operations, pt_docker, cnt_cm_container_operations, adg_rewrites, td_zones.

**Acceptance Scanners**.

1. **Given** an infrastructure issue, ** When** the operator loads systems-issue-troubleshooter, ** Then** it inspects system logs (discovery-agent with tun_tm_system/tun_tm_hosts), finds zombie/hung processes, checks disk space (run df/du), and remediates (deployer-agent with pt_stack/cnt_cm_compose_operations, verifier-agent with pt_docker/cnt_cm_container_operations, dns-configurator with adg_rewrites/td_zones as needed).

## Edge Cases

- Log inspection fails: retry with different log source.
- Process not found: check PID and retry.
- Disk cleanup fails: check permissions and retry.

## Requirements

- **FR-001**: The workflow invokes four agent groups: discovery, deployment, verification, DNS. Rows: `US-SYSTEMS-ISSUE-TROUBLESHOOTER-R001`, `US-SYSTEMS-ISSUE-TROUBLESHOOTER-R001.1` to `.4`.
- **FR-002**: The workflow enforces parallel specialist agent execution. Rows: `US-SYSTEMS-ISSUE-TROUBLESHOOTER-R002`.
- **FR-003**: The workflow remediates with verified actions. Rows: `US-SYSTEMS-ISSUE-TROUBLESHOOTER-R003`.

## Success Criteria

- **SC-001**: The workflow discovers, deploys, verifies, and configures DNS. Rows: `US-SYSTEMS-ISSUE-TROUBLESHOOTER-R001.1` through `.4`.
- **SC-002**: Parallel specialist agent execution is enforced. Rows: `US-SYSTEMS-ISSUE-TROUBLESHOOTER-R002`.

## Assumptions

- The infrastructure-operator agent is available.
- Tunnel-manager and container-manager MCPs are accessible.

## Why a new spec

No spec owns the systems-issue-troubleshooter skill that inspects and remediates infrastructure issues.

## Scope and interfaces

In scope: the systems-issue-troubleshooter skill and its four agent groups.

Out of scope: the individual system logs, the tunnel-manager MCP, and the container-manager MCP.
