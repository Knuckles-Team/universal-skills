---
name: publication-preflight
description: >-
  Perform a read-only final readiness check on a publication artifact and return a
  pass, warning, or block decision with evidence. Use when edited content is about
  to be published, scheduled, sent, uploaded, or handed off and needs checks for
  completeness, links, citations, metadata, accessibility, rights, and approvals.
  Do not use to publish or silently repair the artifact.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'ffa4d67e213bdad7ebb6f1d3d55cf91c7113b2f9af40a251750763adb1e7be71'
  version: '1.9.0'
  author: Knuckles-Team
  domain: content
  skill_type: skill
  tags: [content, publishing, quality-gate, accessibility, rights]
---

# Publication Preflight

Inspect the final artifact without mutating it or triggering any external publication action.

## Gate criteria

Check only criteria relevant to the artifact and channel:

- Required sections, assets, metadata, dates, owners, and calls to action are present.
- Links resolve to the intended destination and citations are syntactically complete.
- Images, audio, video, tables, and interactive elements have appropriate accessible alternatives.
- Rights, licenses, releases, attribution, privacy, and confidential-information reviews are recorded.
- Channel-specific rendering, length, dimensions, encoding, and file-format constraints are met.
- Named reviewers and publication approval are explicit; draft markers and unresolved blockers are absent.
- Sending, posting, uploading, or scheduling targets match the user's stated destination.

Do not infer legal clearance, consent, or approval from silence.

<!-- spec:begin -->
## Goal

Perform a read-only final readiness check on a publication artifact and return a pass, warning, or block decision with evidence.

## Steps

1. Identify the artifact, channel and destination from the request.
   - Run: `ls -l <artifact>`
   - Verify: With `ls -l <artifact>` that the file exists and is readable.
2. Inspect the artifact against the gate criteria above.
   - Run: `grep -rniE "TOD[O]|DRAFT|lorem ipsum|FIXME" <artifact>`
   - Verify: With `grep -rniE "TOD[O]|DRAFT|lorem ipsum|FIXME" <artifact>` that no draft markers remain.
3. Check every link and citation.
   - Run: `grep -oE "https?://[^ )\"]+" <artifact>`
   - Verify: With `grep -oE "https?://[^ )\"]+" <artifact>` that each URL is listed and each resolves to the intended destination.
4. Confirm rights, approvals and accessibility records with `grep -niE "license|credit|approved|alt=" <artifact>`.
   - Run: `grep -niE "license|credit|approved|alt=" <artifact>`
   - Verify: Each has explicit evidence and no approval is inferred from silence.
5. Return the `PASS`, `WARN` or `BLOCK` decision as specified in the output contract.
   - Run: `PASS`
   - Verify: Each check lists status, evidence and the smallest corrective action.

## Outputs

- Each check lists status, evidence and the smallest corrective action.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: With `ls -l <artifact>` that the file exists and is readable | Return BLOCK naming the missing approver and ask for explicit sign-off |
| Step 2 fails | The check did not hold: With `grep -rniE "TOD[O]|DRAFT|lorem ipsum|FIXME" <artifact>` that no draft markers remain | Stop, read the output of `grep -rniE "TOD[O]|DRAFT|lorem ipsum|FIXME" <artifact>`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: With `grep -oE "https?://[^ )\"]+" <artifact>` that each URL is listed and each resolves to the intended destination | Stop, read the output of `grep -oE "https?://[^ )\"]+" <artifact>`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Each has explicit evidence and no approval is inferred from silence | Return BLOCK naming the missing approver and ask for explicit sign-off |
| Step 5 fails | The check did not hold: Each check lists status, evidence and the smallest corrective action | Stop, read the output of `PASS`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Link cannot be checked | Network access blocked or a login wall | Mark the check WARN with the URL listed and ask the owner to confirm manually |
| No approval evidence | Approval was not recorded in the artifact or request | Return BLOCK naming the missing approver and ask for explicit sign-off |
| Artifact changed during review | The file was edited after inspection | Rerun the checks on the latest version and report its modified time |

## Output contract

Return an overall `PASS`, `WARN`, or `BLOCK`, then list each check with status,
evidence location, and the smallest corrective action. A warning must explain why
publication can still proceed; a blocker must identify the missing evidence or approval.
Never perform the publication action as part of this skill.
