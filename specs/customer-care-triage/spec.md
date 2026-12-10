# US-CUSTOMER-CARE-TRIAGE — Classify, draft replies, and escalate customer messages

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `BUSINESS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/customer-care-triage/`
Part: skills.library — Skill library
Depends-on: arbora act/op, microsoft-mail-operations, servicenow-knowledge.
Code: `tests/test_customer_care_triage.py`

## User Scanners & Testing

### User Story 1 - Classify messages, draft replies, and escalate (Priority: P1)

An operator needs to classify inbound customer messages by intent and urgency, draft replies from the profile tone and policies, and escalate to a person. Uses the publish gate — drafts replies but does not send without a grant.

**Acceptance Scanners**.

1. **Given** an inbound customer message, ** When** the operator loads customer-care-triage, ** Then** it reads the message from the mail system (act op=mail.read, returns sender/subject/body), classifies by intent and urgency (act op=knowledge.read_policies, returns intent/urgency labels), drafts a reply in the profile tone (act op=mail.draft, returns draft reply text), and escalates to a person when escalation_rules match (act op=escalation.create, returns escalation ticket).

## Edge Cases

- Message not found: ask user for message_id.
- Policy not found: ask user for policy_id.
- Draft fails: retry with different tone/policy.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-CUSTOMER-CARE-TRIAGE-R001`, `US-CUSTOMER-CARE-TRIAGE-R001.1` to `.4`.
- **FR-002**: The workflow enforces the publish gate before sending. Rows: `US-CUSTOMER-CARE-TRIAGE-R002`.
- **FR-003**: The workflow escalates when escalation_rules match. Rows: `US-CUSTOMER-CARE-TRIAGE-R003`.

## Success Criteria

- **SC-001**: The workflow reads, classifies, drafts, and escalates. Rows: `US-CUSTOMER-CARE-TRIAGE-R001.1` through `.4`.
- **SC-002**: Publish gate enforces before sending. Rows: `US-CUSTOMER-CARE-TRIAGE-R002`.

## Assumptions

- The arbora MCP server is accessible.
- Microsoft Mail and ServiceNow knowledge are configured.

## Why a new spec

No spec owns the customer-care-triage skill that classifies, drafts, and escalates customer messages.

## Scope and interfaces

In scope: the customer-care-triage skill and its four steps.

Out of scope: the individual messages, the arbora act/op calls, and the mail system.
