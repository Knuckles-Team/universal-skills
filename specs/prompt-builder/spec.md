# US-PROMPT-BUILDER — Author and validate canonical system-prompt JSON blueprints

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `AGENT-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/prompt-builder/`
Part: skills.library — Skill library
Depends-on: StructuredPrompt Pydantic model, validate_canonical script, prompt.schema.json.
Code: `tests/test_prompt_builder.py`

## User Scanners & Testing

### User Story 1 - Author and validate StructuredPrompt JSON system prompts (Priority: P1)

An operator needs to author and validate canonical system-prompt JSON blueprints for meristem agents and agent-packages: produce schema-valid JSON with body in instructions.core_directive, and validate against the shared validator (validate_canonical).

**Acceptance Scanners**.

1. **Given** a system prompt to author, ** When** the operator loads prompt-builder, ** Then** it produces valid StructuredPrompt JSON (schema_version="1.0", task slug, type="prompt", source provenance, body in instructions.core_directive, optional metadata/identity/instructions/rules/skills/tools), and validates against validate_canonical (the one shared validator).

## Edge Cases

- JSON schema validation fails: fix missing required fields and retry.
- Core_directive missing: add the core directive body.
- Validation fails: check against prompt.schema.json.

## Requirements

- **FR-001**: The workflow produces StructuredPrompt-compliant JSON. Rows: `US-PROMPT-BUILDER-R001`, `US-PROMPT-BUILDER-R001.1` to `.4`.
- **FR-002**: The workflow enforces body placement in instructions.core_directive. Rows: `US-PROMPT-BUILDER-R002`.
- **FR-003**: The workflow validates against the shared validator. Rows: `US-PROMPT-BUILDER-R003`.

## Success Criteria

- **SC-001**: The workflow authors JSON and validates it. Rows: `US-PROMPT-BUILDER-R001.1` through `.4`.
- **SC-002**: Core_directive is the one canonical body location. Rows: `US-PROMPT-BUILDER-R002`.

## Assumptions

- StructuredPrompt Pydantic model is available.
- validate_canonical script is accessible.

## Why a new spec

No spec owns the prompt-builder skill that authors and validates StructuredPrompt JSON blueprints.

## Scope and interfaces

In scope: the prompt-builder skill and its StructuredPrompt compliance steps.

Out of scope: the individual system prompts, the StructuredPrompt model, and the validator.
