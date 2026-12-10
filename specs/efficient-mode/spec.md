# US-EFFICIENT-MODE — Ultra-compressed communication mode

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `CORE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/efficient-mode/`
Part: skills.library — Skill library
Depends-on: LLM prompt formatting.
Code: `tests/test_efficient_mode.py`

## User Scanners & Testing

### User Story 1 - Enable ultra-compressed communication mode (Priority: P1)

An operator needs ultra-compressed communication mode: cuts token usage ~75% by dropping filler, articles, and pleasantries while keeping full technical accuracy. Activated by "efficient mode", "compressed mode", "less tokens", "be brief", or /efficient.

**Acceptance Scanners**.

1. **Given** an efficient mode trigger, ** When** the operator loads efficient-mode, ** Then** it responds terse (smart engineer style), keeps all technical substance, drops articles (a/an/the), filler (just/really/basically/actually/simply), pleasantries (sure/certainly/of course/happy to), hedging, and conjunctions, allows fragments, uses short synonyms (big not extensive, fix not "implement a solution for"), abbreviates common terms (DB/auth/config/req/res/fn/impl), strips conjunctions, and uses arrows for causality (X -> Y).

## Edge Cases

- User says "stop efficient" or "normal mode": revert to normal mode.
- Uncertain: stay in efficient mode.
- Technical terms: stay exact.
- Code blocks: unchanged.

## Requirements

- **FR-001**: The workflow enforces all efficient mode rules. Rows: `US-EFFICIENT-MODE-R001`, `US-EFFICIENT-MODE-R001.1` to `.1`.
- **FR-002**: The workflow drops filler, articles, and pleasantries. Rows: `US-EFFICIENT-MODE-R002`.
- **FR-003**: The workflow keeps all technical substance exact. Rows: `US-EFFICIENT-MODE-R003`.

## Success Criteria

- **SC-001**: The workflow enforces all efficient mode rules. Rows: `US-EFFICIENT-MODE-R001.1` through `.1`.
- **SC-002**: All technical substance is kept exact. Rows: `US-EFFICIENT-MODE-R003`.

## Assumptions

- The user triggers efficient mode with explicit language.

## Why a new spec

No spec owns the efficient-mode skill that enables ultra-compressed communication mode.

## Scope and interfaces

In scope: the efficient-mode skill and its formatting rules.

Out of scope: the individual responses, the LLM, and the formatting rules.
