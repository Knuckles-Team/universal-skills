---
name: customer-care-triage
description: >-
  Classify inbound messages by intent and urgency, draft replies from the
  profile tone and policies, and escalate to a person. Use when triaging a
  customer message or drafting a response.
license: MIT
metadata:
  spec_digest: '8b129753883b67a1ee9a61fdd9638b8448693d17454cbee91fdc43030c152496'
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

## Composes

`microsoft-mail-operations`, `servicenow-knowledge`

## Gate

Sending a reply waits for the **publish** gate. The skill drafts the reply but
does not send without a grant.

## Steps

1. Read the inbound message from the mail system. Call `act` with
   `op="mail.read"` and `params={"message_id": "<id>"}`. Verify that the
   response returns the sender, subject and body.
2. Classify by intent and urgency. Call `act` with
   `op="knowledge.read_policies"` and `params={"policy_ids": [...]}`.
   Analyse the message content against the policy documents. Assign an intent
   category and an urgency level. Verify that both fields are set.
3. Draft the reply. Compose a response using the profile tone and relevant
   policies. Call `act` with `op="messaging.draft"` and `params={"tone": "<tone>",
   "content": "<content>", "policies": [...]}`. Verify that the draft addresses
   the sender's intent.
4. Check escalation rules. Call `act` with `op="compliance.check_rules"`
   and `params={"intent": "<intent>", "urgency": "<level>"}`. If an escalation
   rule matches, verify that the message is escalated to the designated person.
5. If no escalation is needed, request the publish gate. Call `act` with
   `op="gate.request"` and `params={"gate": "publish", "reason": "send_reply"}`.
   Wait for a grant before sending. Verify the gate status is granted.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Message not found | Message id invalid | Report the missing message and stop. |
| Intent not classified | Content ambiguous | Report with urgency high and escalate for manual review. |
| Publish gate denied | Gate request rejected | Queue the draft for manual review and report `blocked` state. |
| Knowledge base unavailable | System offline | Report and stop with `waiting` state. |

<!-- spec:begin -->
## Goal

Classify, draft replies, and escalate customer messages

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
