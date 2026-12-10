# US-AGENTPAY-SDK — Install and operate the AgentPay SDK for agent-to-agent payments

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/agentpay-sdk/`
Part: skills.library — Skill library
Depends-on: agentpay CLI, wallet daemon, admin CLI.
Code: `tests/test_agentpay_sdk.py`

## User Scanners & Testing

### User Story 1 - Install, configure, and execute AgentPay transactions (Priority: P1)

An operator needs to install and operate the AgentPay SDK: install agentpay, bootstrap wallet, check funding, generate QR/funding instructions, send native assets/ERC-20, approve allowances, broadcast transactions, pay x402-protected APIs (EIP-3009), pay MPP-protected APIs, use plugin-backed merchant flows, configure policy, route manual approvals, and surface pending approvals.

**Acceptance Scanners**.

1. **Given** an AgentPay task, ** When** the operator loads agentpay-sdk, ** Then** it performs the task (install agentpay, bootstrap wallet, check funding, generate QR, send assets, approve, broadcast, pay x402/MPP, configure policy, route approvals, surface pending) using the current CLI behavior instead of stale examples, and surfaces errors for manual approval when needed.

## Edge Cases

- Installation fails: check pip/pnpm and retry.
- Wallet setup fails: retry with different seed phrase.
- Transaction broadcast fails: check gas and retry.
- Manual approval pending: surface to user with approval/rejection options.

## Requirements

- **FR-001**: The workflow supports twelve AgentPay capabilities. Rows: `US-AGENTPAY-SDK-R001`, `US-AGENTPAY-SDK-R001.1` to `.12`.
- **FR-002**: The workflow enforces using current CLI behavior, not stale examples. Rows: `US-AGENTPAY-SDK-R002`.
- **FR-003**: The workflow surfaces manual approvals to the user. Rows: `US-AGENTPAY-SDK-R003`.

## Success Criteria

- **SC-001**: The workflow installs, configures, executes, and surfaces approvals. Rows: `US-AGENTPAY-SDK-R001.1` through `.12`.
- **SC-002**: Current CLI behavior is enforced. Rows: `US-AGENTPAY-SDK-R002`.

## Assumptions

- Python/pnpm is available for installing agentpay.

## Why a new spec

No spec owns the agentpay-sdk skill that installs and operates the AgentPay SDK.

## Scope and interfaces

In scope: the agentpay-sdk skill and its twelve capabilities.

Out of scope: the individual transactions, the agentpay CLI, and the blockchain networks.
