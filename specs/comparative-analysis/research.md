# US-COMPARATIVE-ANALYSIS — Research

## Grounding

- `universal_skills/skills/comparative-analysis/scripts/pin_source.py` pins a source for US-COMPARATIVE-ANALYSIS-R001.1.
- `universal_skills/skills/comparative-analysis/scripts/verify_claims.py` checks claims for US-COMPARATIVE-ANALYSIS-R002.
- `universal_skills/skills/comparative-analysis/scripts/ledger_to_sdd.py` turns a ledger into spec text today, which US-COMPARATIVE-ANALYSIS-R005 changes.
- `universal_skills/skills/comparative-analysis/references/license_compatibility.md` holds a licence table today, which US-COMPARATIVE-ANALYSIS-R003 changes.
- `universal_skills/skills/comparative-analysis-workflow/SKILL.md` names five agents and eleven steps, which US-COMPARATIVE-ANALYSIS-R007 and US-COMPARATIVE-ANALYSIS-R010 take over.

## Assumptions

- A-1: The engine is the one place for classes and verdicts. Status: decided D-1. Decision: the skill sends findings and renders the record.
- A-2: A sample of claims is enough. Status: decided D-2. Decision: 20 percent, at least 10, are read again.
- A-3: Agents of one run may write to one comparison at the same time. Status: decided D-3. Decision: a stale revision is read again once, because finding ids come from the content.

## Gap sweep

- crud: US-COMPARATIVE-ANALYSIS-R004
- consumers: US-COMPARATIVE-ANALYSIS-R005
- config: n/a: the skill has no settings
- docs: US-COMPARATIVE-ANALYSIS-R004
- observability: US-COMPARATIVE-ANALYSIS-R002
- security-privacy: US-COMPARATIVE-ANALYSIS-R003
- performance: US-COMPARATIVE-ANALYSIS-R001.4
- deploy: n/a: the skill ships with the skill library
- non-goals: n/a: spec.md states them under Scope and interfaces

## Contradictions

- same-repo: C-1
- cross-repo-index: none found
- constitution: none found
- ecosystem-boundaries: none found
- C-1: The skill keeps scores and a licence table of its own, while the engine record holds classes and verdicts. Resolution: decided D-1; see US-COMPARATIVE-ANALYSIS-R003 and US-COMPARATIVE-ANALYSIS-R004.
- D-1: The engine record wins. The skill keeps no second matrix, score or licence table.
- D-2: The sample is chosen from the claim digest, so a repeat checks the same claims.
- D-3: One comparison is shared by all agents of a run.
- D-4: One skill holds the comparison, alone or in parallel. The maintainer decided this on 2026-12-21.

## Alternatives

- Keep the scores in the skill. Rejected: two runs then give two answers for the same facts.
- Write spec rows directly. Rejected: a gap needs the decision of a person first.
- One comparison for each agent and a merge at the end. Rejected: the merge would be a second matrix.
- A second skill for the parallel run. Rejected: two skills would state the same rules, and a user would have to choose.

## Review

- Author: spec writer, group evolve
- Reviewer: open. The independent review of this spec has not run yet.
