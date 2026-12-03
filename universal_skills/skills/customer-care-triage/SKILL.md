---
name: customer-care-triage
description: >-
  Classify inbound messages by intent and urgency, draft replies from the
  profile tone and policies, and escalate to a person. Use when triaging a
  customer message or drafting a response.
license: MIT
metadata:
  version: '1.7.0'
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

## Steps

Each step reaches its system through a connector: call `find` with the step's intent to
name the connector and tool, then pass them to `fleet.call`.

1. Read the inbound message from the mail system. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"message_id": "<id>"}}`. Verify that the
   response returns the sender, subject and body.
2. Classify by intent and urgency. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"policy_ids": [...]}}`.
   Analyse the message content against the policy documents. Assign an intent
   category and an urgency level. Verify that both fields are set.
3. Draft the reply. Compose a response using the profile tone and relevant
   policies. Call `act` with `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"tone": "<tone>",
   "content": "<content>", "policies": [...]}}`. Verify that the draft addresses
   the sender's intent.
4. Check escalation rules. Call `act` with `op="fleet.call"`
   and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"intent": "<intent>", "urgency": "<level>"}}`. If an escalation
   rule matches, verify that the message is escalated to the designated person.
5. If no escalation is needed, request the publish gate. Call `act` with
   `op="fleet.call"` and `params={"server": "<connector>", "tool": "<tool>", "arguments": {"gate": "publish", "reason": "send_reply"}}`.
   Wait for a grant before sending. Verify the gate status is granted.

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
