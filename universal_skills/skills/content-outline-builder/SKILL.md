---
name: content-outline-builder
description: >-
  Turn an approved content brief and source packet into a structured, evidence-aware
  outline with a thesis, section purposes, claim placement, and source mapping. Use
  when a user has a topic, audience, objective, and research but needs the argument
  organized before drafting. Do not use to research sources, write the full draft,
  or publish content.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '5329aa2d7bdebd1e3e8043e78d11a79d720b2558fcf04fc7eec2b5835e8b72c5'
  version: '1.9.0'
  author: Knuckles-Team
  domain: content
  skill_type: skill
  tags: [content, outline, editorial, structure, evidence]
---

# Content Outline Builder

Create one outline from the supplied brief and evidence. Preserve uncertainty and
leave unsupported claims visibly unresolved.

## Required inputs

- Audience, objective, channel or format, target length, voice, and call to action.
- Approved source packet with stable source identifiers.
- Mandatory points, prohibited claims, and publication constraints.

If an input is missing, mark it as an open question. Do not invent research to fill
the gap.

## Output contract

Return:

- Three title options and one-sentence audience promise.
- Thesis and the logical progression that supports it.
- Ordered sections with purpose, key claims, source IDs, suggested evidence, and
  transition intent.
- Opening and closing strategy, call to action, and optional visual opportunities.
- Open questions, unsupported claims, and scope cuts needed to meet the target length.

Map each factual claim to at least one source ID. Label interpretation, prediction,
and opinion distinctly from sourced fact.

<!-- spec:begin -->
## Goal

Turn an approved content brief and source packet into a structured, evidence-aware outline with a thesis, section purposes, claim placement, and source mapping.

## Steps

1. Check that the brief and source packet are complete. Run `ls` on the supplied files.
   - Run: `ls`
   - Verify: Audience, objective, format, length, voice, and call to action are each present or listed as open questions.
2. State the thesis and the logical progression. Run `grep -n -i "thesis" outline.md`.
   - Run: `grep -n -i "thesis" outline.md`
   - Verify: The thesis is one sentence and every section below traces to it.
3. Build ordered sections with purpose, key claims, source IDs, evidence, and transition intent.
   - Run: `grep -c "Source IDs" outline.md`
   - Verify: `grep -c "Source IDs" outline.md` equals the number of sections.
4. Map each factual claim to a source ID and label interpretation, prediction, and opinion. Run `grep -n "UNSUPPORTED" outline.md`.
   - Run: `grep -n "UNSUPPORTED" outline.md`
   - Verify: Every unmapped claim appears in the open-questions list.
5. Run the quality checks and finish the output contract. Run `grep -c -i "title option" outline.md`.
   - Run: `grep -c -i "title option" outline.md`
   - Verify: There are three title options, a closing strategy, and scope cuts, and that no full draft prose is embedded.

## Outputs

- There are three title options, a closing strategy, and scope cuts, and that no full draft prose is embedded.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Audience, objective, format, length, voice, and call to action are each present or listed as open questions | Mark it unsupported in open questions and do not research new sources |
| Step 2 fails | The check did not hold: The thesis is one sentence and every section below traces to it | Stop, read the output of `grep -n -i "thesis" outline.md`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: `grep -c "Source IDs" outline.md` equals the number of sections | List scope cuts in the output and drop the weakest section |
| Step 4 fails | The check did not hold: Every unmapped claim appears in the open-questions list | Mark it unsupported in open questions and do not research new sources |
| Step 5 fails | The check did not hold: There are three title options, a closing strategy, and scope cuts, and that no full draft prose is embedded | Stop, read the output of `grep -c -i "title option" outline.md`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| A claim has no source ID | Source packet does not cover it | Mark it unsupported in open questions and do not research new sources |
| Two sections do the same job | Overlapping scope | Merge them or reassign claims so each section has a unique purpose |
| Outline overshoots target length | Too many sections for the word budget | List scope cuts in the output and drop the weakest section |

## Quality checks

- Give every section a unique job in advancing the thesis.
- Place definitions before dependent arguments and evidence beside the claim it supports.
- Remove repetition, orphan sections, and claims outside the audience promise.
- Keep the outline at planning granularity; do not hide a full draft inside it.
