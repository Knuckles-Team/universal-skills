# US-CANOPY — Arbora's front door: live architecture website and MCP entry point

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CORE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/canopy/`
Part: skills.library — Skill library
Depends-on: arbora MCP (six intent tools: find, ask, why, write, act, manage).
Code: `tests/test_canopy.py`

## User Scanners & Testing

### User Story 1 - Use arbora's six intent tools via Canopy (Priority: P1)

An operator needs to use Canopy as arbora's front door: the live architecture website and entry point to the ecosystem through arbora's MCP door. Reach every operation, connector tool, skill, and agent with the six intent tools find, ask, why, write, act, and manage.

**Acceptance Scanners**.

1. **Given** an ecosystem task, ** When** the operator loads canopy, ** Then** it uses the correct intent tool (find: discover operations/connectors/skills/agents with params; ask: read graph questions/records/workstreams/run status; why: explain a result/decision/lineage; write: record facts/checkpoints/caller-owned writes; act: run fleet tool calls/registered agents/workflows; manage: configure the platform), and uses the correct op="operation_id" with params={...} or intent="..." with op empty.

## User Scanners & Testing

### Six Intent Tools

| Tool | Use it to |
|---|---|
| find | Discover operations, connector tools, skills, agents, with their params |
| ask | Read: graph questions, records, workstreams, run status |
| why | Explain a result, a decision, or a lineage |
| write | Record facts, checkpoints, and other caller-owned writes |
| act | Run things: fleet tool calls, registered agents, workflows |
| manage | Configure the platform |

## Edge Cases

- Operation not found: use find to discover available operations.
- Tool call fails: check params and retry.
- Platform configuration needed: use manage tool.

## Requirements

- **FR-001**: The workflow supports six intent tools. Rows: `US-CANOPY-R001`, `US-CANOPY-R001.1` to `.6`.
- **FR-002**: The workflow enforces op="..." with params={} or intent="..." with op empty. Rows: `US-CANOPY-R002`.
- **FR-003**: The workflow supports all arbora operations, connectors, skills, and agents. Rows: `US-CANOPY-R003`.

## Success Criteria

- **SC-001**: The workflow uses all six intent tools. Rows: `US-CANOPY-R001.1` through `.6`.
- **SC-002**: Correct tool signature is enforced (op + params or intent). Rows: `US-CANOPY-R002`.

## Assumptions

- The arbora MCP server is accessible.

## Why a new spec

No spec owns the canopy skill that provides arbora's front door and six intent tools.

## Scope and interfaces

In scope: the canopy skill and its six intent tools.

Out of scope: the individual operations, the arbora MCP server, and the six intent tools.
