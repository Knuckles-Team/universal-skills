---
name: security-tools-security-threat-model
description: >-
  Repository-grounded threat modeling that enumerates trust boundaries, assets, attacker capabilities, abuse paths, and mitigations, and writes a concise Markdown threat model. Trigger only when the user explicitly asks to threat model a codebase or path, enumerate threats/abuse paths, or perform AppSec threat modeling.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '63d4466811ebefe679de49d7379736ab8812da076cf5233505504638de77d3eb'
  version: '1.9.0'
  author: Knuckles-Team
  domain: infrastructure
  skill_type: skill
  tags: [security, threat-modeling, guidelines, docs]
---
# Threat Model Source Code Repo

Scope: Repository-grounded threat modeling that enumerates trust boundaries, assets, attacker capabilities, abuse paths, and mitigations, and writes a concise Markdown threat model. Trigger only when the user explicitly asks to threat model a codebase or path, enumerate threats/abuse paths, or perform AppSec threat modeling. Do not trigger for general architecture summaries, code review, or non-security design work.

Deliver an actionable AppSec-grade threat model that is specific to the repository or a project path, not a generic checklist. Anchor every architectural claim to evidence in the repo and keep assumptions explicit. Prioritizing realistic attacker goals and concrete impacts over generic checklists.

## Quick start

1) Collect (or infer) inputs:
- Repo root path and any in-scope paths.
- Intended usage, deployment model, internet exposure, and auth expectations (if known).
- Any existing repository summary or architecture spec.
- Use prompts in `references/prompt-template.md` to generate a repository summary.
- Follow the required output contract in `references/prompt-template.md`. Use it verbatim when possible.

<!-- spec:begin -->
## Goal

Repository-grounded threat modeling that enumerates trust boundaries, assets, attacker capabilities, abuse paths, and mitigations, and writes a concise Markdown threat model.

## Steps

1. Collect the repo root, in-scope paths and deployment context, and read the output contract with `sed -n 1,200p references/prompt-template.md`.
   - Run: `sed -n 1,200p references/prompt-template.md`
   - Verify: Scope and exposure are written down before analysis starts.
2. Map components, entrypoints and data stores from the repo with `grep -rn "route\|listen\|argparse" <in-scope path>`.
   - Run: `grep -rn "route\|listen\|argparse" <in-scope path>`
   - Verify: Every component you cite has a file path as evidence.
3. Enumerate trust boundaries, assets, attacker capabilities and abuse paths, drafting them in `<repo-or-dir-name>-threat-model.md`.
   - Run: `<repo-or-dir-name>-threat-model.md`
   - Verify: `grep -n -i "boundar\|asset" <repo-or-dir-name>-threat-model.md` finds both, and verify that each threat names an asset, a boundary and a stated assumption.
4. Ask the user 1-3 questions on the assumptions that drive ranking and list the open ones under an Assumptions heading in `<repo-or-dir-name>-threat-model.md`.
   - Run: `<repo-or-dir-name>-threat-model.md`
   - Verify: The user answered or that each open assumption is recorded before the report.
5. Write the report to `<repo-or-dir-name>-threat-model.md`.
   - Run: `<repo-or-dir-name>-threat-model.md`
   - Verify: With `grep -c "^## " <repo-or-dir-name>-threat-model.md` that the sections match `references/prompt-template.md`, and that runtime and CI/dev are separated.

## Outputs

- With `grep -c "^## " <repo-or-dir-name>-threat-model.md` that the sections match `references/prompt-template.md`, and that runtime and CI/dev are separated.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Scope and exposure are written down before analysis starts | Follow the section list in the Workflow below and state in the report that the template was unavailable |
| Step 2 fails | The check did not hold: Every component you cite has a file path as evidence | Delete unsupported items and cite a file path for each remaining threat |
| Step 3 fails | The check did not hold: `grep -n -i "boundar\|asset" <repo-or-dir-name>-threat-model.md` finds both, and verify that each threat names an asset, a boundary and a stated assumption | Stop, read the output of `<repo-or-dir-name>-threat-model.md`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The user answered or that each open assumption is recorded before the report | List the unresolved assumptions in the report and mark dependent mitigations as conditional |
| Step 5 fails | The check did not hold: With `grep -c "^## " <repo-or-dir-name>-threat-model.md` that the sections match `references/prompt-template.md`, and that runtime and CI/dev are separated | Follow the section list in the Workflow below and state in the report that the template was unavailable |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `references/prompt-template.md` is missing | The reference files were not shipped with the skill copy | Follow the section list in the Workflow below and state in the report that the template was unavailable |
| Threats read like a generic checklist | Claims are not anchored to repo evidence | Delete unsupported items and cite a file path for each remaining threat |
| The user does not answer the assumption questions | Context is unavailable | List the unresolved assumptions in the report and mark dependent mitigations as conditional |
| Scope covers CI, tests and examples as runtime | Runtime and tooling were not separated | Re-map entrypoints and exclude out-of-scope paths explicitly |

## Workflow

### 1) Scope and extract the system model
- Identify primary components, data stores, and external integrations from the repo summary.
- Identify how the system runs (server, CLI, library, worker) and its entrypoints.
- Separate runtime behavior from CI/build/dev tooling and from tests/examples.
- Map the in-scope locations to those components and exclude out-of-scope items explicitly.
- Do not claim components, flows, or controls without evidence.

### 2) Derive boundaries, assets, and entry points
- Enumerate trust boundaries as concrete edges between components, noting protocol, auth, encryption, validation, and rate limiting.
- List assets that drive risk (data, credentials, models, config, compute resources, audit logs).
- Identify entry points (endpoints, upload surfaces, parsers/decoders, job triggers, admin tooling, logging/error sinks).

### 3) Calibrate assets and attacker capabilities
- List the assets that drive risk (credentials, PII, integrity-critical state, availability-critical components, build artifacts).
- Describe realistic attacker capabilities based on exposure and intended usage.
- Explicitly note non-capabilities to avoid inflated severity.


### 4) Enumerate threats as abuse paths
- Prefer attacker goals that map to assets and boundaries (exfiltration, privilege escalation, integrity compromise, denial of service).
- Classify each threat and tie it to impacted assets.
- Keep the number of threats small but high quality.

### 5) Prioritize with explicit likelihood and impact reasoning
- Use qualitative likelihood and impact (low/medium/high) with short justifications.
- Set overall priority (critical/high/medium/low) using likelihood x impact, adjusted for existing controls.
- State which assumptions most influence the ranking.

### 6) Validate service context and assumptions with the user
- Summarize key assumptions that materially affect threat ranking or scope, then ask the user to confirm or correct them.
- Ask 1–3 targeted questions to resolve missing context (service owner and environment, scale/users, deployment model, authn/authz, internet exposure, data sensitivity, multi-tenancy).
- Pause and wait for user feedback before producing the final report.
- If the user declines or can’t answer, state which assumptions remain and how they influence priority.

### 7) Recommend mitigations and focus paths
- Distinguish existing mitigations (with evidence) from recommended mitigations.
- Tie mitigations to concrete locations (component, boundary, or entry point) and control types (authZ checks, input validation, schema enforcement, sandboxing, rate limits, secrets isolation, audit logging).
- Prefer specific implementation hints over generic advice (e.g., "enforce schema at gateway for upload payloads" vs "validate inputs").
- Base recommendations on validated user context; if assumptions remain unresolved, mark recommendations as conditional.

### 8) Run a quality check before finalizing
- Confirm all discovered entrypoints are covered.
- Confirm each trust boundary is represented in threats.
- Confirm runtime vs CI/dev separation.
- Confirm user clarifications (or explicit non-responses) are reflected.
- Confirm assumptions and open questions are explicit.
- Confirm that the format of the report matches closely the required output format defined in prompt template: `references/prompt-template.md`
- Write the final Markdown to a file named `<repo-or-dir-name>-threat-model.md` (use the basename of the repo root, or the in-scope directory if you were asked to model a subpath).


## Risk prioritization guidance (illustrative, not exhaustive)
- High: pre-auth RCE, auth bypass, cross-tenant access, sensitive data exfiltration, key or token theft, model or config integrity compromise, sandbox escape.
- Medium: targeted DoS of critical components, partial data exposure, rate-limit bypass with measurable impact, log/metrics poisoning that affects detection.
- Low: low-sensitivity info leaks, noisy DoS with easy mitigation, issues requiring unlikely preconditions.

## References

- Output contract and full prompt template: `references/prompt-template.md`
- Optional controls/asset list: `references/security-controls-and-assets.md`

Only load the reference files you need. Keep the final result concise, grounded, and reviewable.
