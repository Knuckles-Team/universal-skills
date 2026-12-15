# US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT — Research

## Grounding

- Requirement source: `specs/agent-workflows-subagent-driven-development/spec.md:1` states the workflow contract these rows file.
- Bound test: `tests/test_agent_workflows_subagent_driven_development.py:1` binds every leaf row with a generic content check.
- Skill file: `universal_skills/skills/agent-workflows-subagent-driven-development/SKILL.md:1` is the shipped skill these rows describe.

## Assumptions

- A-1: The shipped skill file exists and its bound test reads it as static text. Status: resolved-by-fact `universal_skills/skills/agent-workflows-subagent-driven-development/SKILL.md:1`. Decision: the rows describe the file as it ships and the generic checks as they run.

## Gap sweep

- crud: n/a: the skill writes no data
- consumers: n/a: an agent harness reads the skill file; no code consumer exists
- config: n/a: the skill files no setting
- docs: n/a: spec.md is the documentation; no separate docs file
- observability: n/a: the skill emits no trace event or metric
- security-privacy: n/a: the skill text holds no private data
- performance: n/a: the bound test reads one static file
- deploy: n/a: the skill ships in the existing package through the existing entry point
- non-goals: n/a: these rows file shipped behaviour; they change no behaviour

## Contradictions

- same-repo: none found; no other spec owns this skill
- cross-repo-index: none found; the spec ID prefix is unique in the index
- constitution: none found; the skill is atomic and portable
- ecosystem-boundaries: none found; universal-skills owns the skill content

## Alternatives

- Leave the family spec.md-only. Rejected: the standard files every row in requirements.md with a bound test.

## Review

- Author: the lane spec-universal-skills generator
- Reviewer: independent review agent (spec-red-team)
