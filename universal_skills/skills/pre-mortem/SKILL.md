---
name: pre-mortem
description: >-
  Gary Klein's and Daniel Kahneman's 30-year-old prospective hindsight technique to stress-test high-stakes decisions by time-traveling 6 months into the future when the plan is dead, reverse-engineering failure modes, spawning parallel investigators, and synthesizing revised plans/checklists.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '2632500a156a4e87799b79ea366af16a8b3ac2292a4856f6ac1fa2a0c5559ce6'
  version: '1.9.0'
  author: Knuckles-Team
  domain: product
  skill_type: skill
  categories: [Productivity]
  tags: [pre-mortem, planning, risk-analysis, decision-making, strategy]
---
# Pre-Mortem Skill (pre-mortem)

Stress-test plans and design documents using Gary Klein's "prospective hindsight" technique. Time-travel 6 months into the future to a state where your plan has failed completely, reverse-engineer why it failed, spawn parallel investigators to analyze each failure, and synthesize early warning signs, a revised plan, and a pre-launch checklist.

---

## Overview

A pre-mortem is one of the most powerful risk mitigation tools available. It operates under a simple cognitive shift: **instead of asking "what might go wrong?", you state "it is 6 months in the future, and this project has completely failed. Let's write the history of that failure."**

This cognitive shift bypasses groupthink, unlocks creative skepticism, and exposes deep, unexamined assumptions before a single line of code is written or deployed.

---

<!-- spec:begin -->
## Goal

Gary Klein's and Daniel Kahneman's 30-year-old prospective hindsight technique to stress-test high-stakes decisions by time-traveling 6 months into the future when the plan is dead, reverse-engineering failure modes, spawning parallel investigators, and synthesizing revised plans/checklists.

## Steps

1. Gather the plan context from the conversation and workspace with `ls` and `grep -n "goal" <plan-file>`.
   - Run: `ls`
   - Verify: Scope, audience, stack and success criteria are all identified, or ask the user focused questions one at a time.
2. Generate 4 to 9 distinct failure modes written in the past tense in the `failure_generation` output.
   - Run: `failure_generation`
   - Verify: Each failure mode is specific to the plan and names a different root cause.
3. Spawn one investigator per failure mode in `parallel_investigators` to write the case study, hidden assumption and early warning signs.
   - Run: `parallel_investigators`
   - Verify: Every failure mode has all three outputs.
4. Synthesize in the `synthesis` output the most likely failure, most dangerous failure, root assumption, revised plan and pre-launch checklist.
   - Run: `synthesis`
   - Verify: The revised plan differs concretely from the original and the checklist has 3 to 5 testable items.
5. Write the HTML report and the markdown transcript, for example to `pre-mortem-report.html`.
   - Run: `pre-mortem-report.html`
   - Verify: `ls pre-mortem-report.html` lists the file and that it contains the risk matrix and checklist.

## Outputs

- `ls pre-mortem-report.html` lists the file and that it contains the risk matrix and checklist.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Scope, audience, stack and success criteria are all identified, or ask the user focused questions one at a time | Re-run Step 1 with `ls` and `grep -n "TODO" <plan-file>` over the plan docs, then ask the user focused questions one at a time. |
| Step 2 fails | The check did not hold: Each failure mode is specific to the plan and names a different root cause | Merge overlapping modes so each names a distinct root cause before spawning investigators. |
| Step 3 fails | The check did not hold: Every failure mode has all three outputs | Merge overlapping modes so each names a distinct root cause before spawning investigators. |
| Step 4 fails | The check did not hold: The revised plan differs concretely from the original and the checklist has 3 to 5 testable items | Add at least one concrete change per failure mode and diff it against the original plan. |
| Step 5 fails | The check did not hold: `ls pre-mortem-report.html` lists the file and that it contains the risk matrix and checklist | Stop, read the output of `pre-mortem-report.html`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 1: gather_context
The agent scans the active conversation and the local workspace (including design documents, plans, and configuration files) to build a comprehensive understanding of the proposed plan:
- Determine the scope, target audience, execution steps, technology stack, and success criteria.
- If the current context is insufficient to conduct a rigorous pre-mortem, the agent must ask highly focused, sequential questions (one at a time) to extract the necessary plan details. No pre-existing brief is required.

### Step 2: failure_generation [depends_on: gather_context]
The agent shifts the cognitive frame: **"It is 6 months in the future. The plan has failed catastrophically. It is a smoking ruin."**
- Generate a list of realistic, distinct failure modes (typically 4 to 9 depending on the complexity of the plan).
- Each failure mode must be genuine, specific to the plan, and cover technical, operational, organizational, or dependency failures. Avoid generic or superficial answers.

### Step 3: parallel_investigators [depends_on: failure_generation]
For each generated failure mode, the agent spawns (or simulates the parallel execution of) independent specialized sub-agent investigators:
- Each investigator goes deep into its assigned failure mode.
- Each investigator produces:
  - **A detailed case study** of how this specific failure played out step-by-step.
  - **The single biggest hidden assumption** that enabled this failure.
  - **Early warning signs** (telemetry, metrics, behavioral indicators) that would be visible weeks before the crash.

### Step 4: synthesis [depends_on: parallel_investigators]
The agent compiles and synthesizes the findings of the parallel investigators into a structured strategic output:
- **Most Likely Failure**: The failure mode with the highest probability that requires immediate, proactive changes.
- **Most Dangerous Failure**: The high-impact, existential failure mode that is worth purchasing insurance against, even if less likely.
- **Root Assumption**: The single most significant hidden assumption underpinning the original plan.
- **Revised Plan**: An actionable, updated version of the plan with specific, concrete changes mapped directly to the discovered failure modes.
- **Pre-Launch Checklist**: A list of 3-5 concrete, testable conditions that must be verified before shipping the plan.

### Step 5: visual_reporting [depends_on: synthesis]
The agent outputs the final pre-mortem results in two high-fidelity formats:
- **Visual HTML Report**: A premium, beautifully styled HTML document (rendered using premium CSS, curated dark palettes, elegant gradients, and clear typography) containing the synthesis and a summary of the investigator findings.
- **Markdown Transcript**: A clean, comprehensive markdown transcript detailing the full step-by-step reasoning of each parallel investigator.

---

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Failure modes read as generic | Plan context was too thin | Re-run Step 1 with `ls` and `grep -n "TODO" <plan-file>` over the plan docs, then ask the user focused questions one at a time. |
| Investigators duplicate each other | Failure modes overlap | Merge overlapping modes so each names a distinct root cause before spawning investigators. |
| Revised plan equals original | Synthesis only restated risks | Add at least one concrete change per failure mode and diff it against the original plan. |

---


## Visual Report Aesthetics

To wow the user and create a premium product feel, the Visual HTML Report should adhere to the following design aesthetics:
- **Color Palette**: Dark mode base (`#0f172a`, `#1e293b`) with vibrant, high-contrast semantic accents (e.g., deep ruby `#ef4444` for failures, glowing emerald `#10b981` for checklist items, and warm amber `#f59e0b` for assumptions).
- **Typography**: Modern typography utilizing premium Google Fonts (e.g., *Outfit* or *Inter*).
- **Interactive Elements**: CSS-based accordion drawers for case studies, interactive checkboxes for the pre-launch checklist, and sleek, glassmorphic container cards with subtle hover transitions.
- **Structure**:
  1. Header with plan name, version, and the simulated future failure date.
  2. A "Risk Profile Matrix" displaying the *Most Likely* vs. *Most Dangerous* failures.
  3. "The Investigators' Files" containing the detailed case studies and early warning signs.
  4. The "Revised Plan" showing side-by-side or clear diffs of modifications.
  5. The interactive "Pre-Launch Checklist".

---

## Best Practices

- **Avoid Complacency**: Do not list trivial or obvious failure modes (e.g., "the server ran out of disk space" unless it is highly probable). Push for nuanced architectural or social failure paths.
- **Prospective Hindsight Frame**: Ensure the language in Step 2 and Step 3 is strictly written in the **past tense** as if the failure has already occurred.
- **Actionability**: A pre-mortem is only valuable if it changes the current plan. The "Revised Plan" must have clear, tangible differences from the original.
