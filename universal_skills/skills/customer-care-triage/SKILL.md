---
name: customer-care-triage
description: >-
  Classify inbound messages by intent and urgency, draft replies from the
  profile tone and policies, and escalate to a person. Use when triaging a
  customer message or drafting a response.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '2bdbdb000f889fd1d9c6b743f815df90fbb5fca4d8d0422f20950485abe8f784'
  version: '1.9.0'
  domain: business-roles
  skill_type: skill
  tags: [customer-care, triage, messaging, escalation]
---

# Customer Care Inbox Triage

Classifies messages, drafts replies, and escalates when needed.

## Profile inputs

The skill reads from the business profile: `tone` (writing tone), `policies`
(list of policy documents), `mail_system`, `escalation_rules` (list of rules
matching intent to escalation).

Read the profile first: call `ask` with `op="eg.storage.KvGet"` and
`params={"namespace": "business.profile", "key": "profile", "shared": true}`.
Stop and ask the owner when a field listed above is absent.

## Composes

`microsoft-mail-operations`, `servicenow-knowledge`

## Gate

Sending a reply waits for the **publish** gate. The skill drafts the reply but
does not send without a grant.

Reach the gate through the served approval operations. A gated `act` call
without `execute` opens the approval item. Call `ask` with `op="approvals.get"` for
that item and proceed only when its state is `approved`. A pending or denied item
ends the run at the gate.

<!-- spec:begin -->
## Goal

Classify inbound messages by intent and urgency, draft replies from the profile tone and policies, and escalate to a person.

## Steps

1. Read the inbound message from the mail system. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"message_id": "<id>"}}`.
   - Run: `act`
   - Verify: Verify that the response returns the sender, subject and body.
2. Classify by intent and urgency. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"policy_ids": [...]}}`. Analyse the message content against the policy documents. Assign an intent category and an urgency level.
   - Run: `act`
   - Verify: Verify that both fields are set.
3. Draft the reply. Compose a response using the profile tone and relevant policies. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"tone": "<tone>", "content": "<content>", "policies": [...]}}`.
   - Run: `act`
   - Verify: Verify that the draft addresses the sender's intent.
4. Check escalation rules. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"intent": "<intent>", "urgency": "<level>"}}`. If an escalation rule matches, verify that the message is escalated to the designated person.
   - Run: `act`
   - Verify: Check escalation rules. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"intent": "<intent>", "urgency": "<level>"}}`. If an escalation rule matches, verify that the message is escalated to the designated person.
5. If no escalation is needed, request the publish gate. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"gate": "publish", "reason": "send_reply"}}`. Wait for a grant before sending.
   - Run: `act`
   - Verify: Verify the gate status is granted.

## Outputs

- Verify the gate status is granted.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that the response returns the sender, subject and body | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Verify that both fields are set | Report with urgency high and escalate for manual review. |
| Step 3 fails | The check did not hold: Verify that the draft addresses the sender's intent | Report with urgency high and escalate for manual review. |
| Step 4 fails | The check did not hold: Check escalation rules. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"intent": "<intent>", "urgency": "<level>"}}`. If an escalation rule matches, verify that the message is escalated to the designated person | Stop, read the output of `act`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: Verify the gate status is granted | Queue the draft for manual review and report `blocked` state. |
<!-- spec:end -->

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Message not found | Message id invalid | Report the missing message and stop. |
| Intent not classified | Content ambiguous | Report with urgency high and escalate for manual review. |
| Publish gate denied | Gate request rejected | Queue the draft for manual review and report `blocked` state. |
| Knowledge base unavailable | System offline | Report and stop with `waiting` state. |

## Run record

End every run with one record with three fields: `done` (the items finished),
`exceptions` (the items that need a person) and `next_gate` (the gate the run
waits at, or `none`).
