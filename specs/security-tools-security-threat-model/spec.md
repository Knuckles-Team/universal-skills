# US-SECURITY-TOOLS-SECURITY-THREAT-MODEL — Repository-grounded threat modeling

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/security-tools-security-threat-model/`
Depends-on: references/prompt-template.md, repo scripts.
Code: `tests/test_security_threat_model.py`

## User Scenarios & Testing

### User Story 1 - Generate a threat model for a codebase (Priority: P1)

An operator needs repository-grounded threat modeling: enumerate trust boundaries, assets, attacker capabilities, abuse paths, and mitigations, and write a concise Markdown threat model. The workflow is triggered only when the user explicitly asks to threat model a codebase or path.

**Acceptance Scenarios**.

1. **Given** a repo root and in-scope paths, **When** the operator loads security-threat-model, **Then** it collects inputs (repo root, deployment context, existing summary, output contract from references/prompt-template.md), maps components/entrypoints/data stores from the repo (grep route/listen/argparse, every component has file path evidence), enumerates trust boundaries/assets/attacker capabilities/abuse paths in threat-model.md (both boundary and asset found per threat, each names asset/boundary/assumption), asks the user 1-3 questions on assumptions (open assumptions recorded), and writes the report (sections match prompt-template.md, runtime and CI/dev separated).

### User Story 2 - Enforce prompt template compliance (Priority: P1)

The workflow must follow the output contract in references/prompt-template.md verbatim when possible.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads Step 5, **Then** it finds the explicit "sections match references/prompt-template.md" requirement.

## Edge Cases

- prompt-template.md missing: follow the section list from the workflow and state in the report that the template was unavailable.
- No evidence for a component: mark as assumption.
- User does not answer questions: record open assumptions.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R001`, `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R001.1` to `.5`.
- **FR-002**: The workflow enforces prompt template compliance. Rows: `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R003`.

## Success Criteria

- **SC-001**: The workflow collects, maps, enumerates, questions, and writes. Rows: `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R001.1` through `.5`.
- **SC-002**: Report sections match the prompt template. Rows: `US-SECURITY-TOOLS-SECURITY-THREAT-MODEL-R002`.

## Assumptions

- references/prompt-template.md exists in the skill directory.
- The repo is accessible at the provided path.

## Why a new spec

No spec owns the security-threat-model skill that performs repository-grounded threat modeling.

## Scope and interfaces

In scope: the security-threat-model skill and its five steps.

Out of scope: the individual codebase, the prompt template, and the threat model output file.
