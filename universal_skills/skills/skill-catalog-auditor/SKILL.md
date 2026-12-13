---
name: skill-catalog-auditor
description: >-
  Audit a skill catalog for routing quality, atomicity, workflow DAG integrity, placeholder content, team-config drift, broken resource links, and taxonomy consistency. Use when reviewing all SKILL.md files in a repository, deciding which skills to refine or retire, checking a catalog migration, or producing a complete per-skill quality report for canonical catalog entries.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '668fef00f716eff637fb3039e29c250ca89e523230df39596fc532c1356b96f4'
  version: '1.9.0'
  author: Knuckles-Team
  domain: agent-tools
  skill_type: skill
  tags: [skills, audit, catalog, quality, atomicity, workflows]
---

# Skill Catalog Auditor

Scope: Audit a skill catalog for routing quality, atomicity, workflow DAG integrity, placeholder content, team-config drift, broken resource links, and taxonomy consistency. Use when reviewing all SKILL.md files in a repository, deciding which skills to refine or retire, checking a catalog migration, or producing a complete per-skill quality report for canonical catalog entries. Use it when nested template assets must remain outside catalog counts. Do not use to author a single new skill; use skill-builder or skill-workflow-builder instead.

Run a deterministic, read-only assessment across canonical `SKILL.md` files.
Bundled `assets/` templates and generated `skill_graphs/` are deliberately excluded
because they are resources, not installable catalog entries. Use the findings as
evidence for targeted edits; do not mechanically expand concise skills merely to
silence advisory checks. This is a structural lint, not a substitute for qualitative,
safety, or freshness review.

## Run the audit

From the universal-skills repository root:

```bash
python universal_skills/skills/skill-catalog-auditor/scripts/audit_catalog.py \
  universal_skills
```

Use `--format json` for automation or `--format markdown --output <path>` for a
reviewable catalog report. The default exit policy fails only on structural
errors. Use `--fail-on warning` when establishing a fully clean catalog.

<!-- spec:begin -->
## Goal

Audit a skill catalog for routing quality, atomicity, workflow DAG integrity, placeholder content, team-config drift, broken resource links, and taxonomy consistency.

## Steps

1. Change to the universal-skills repository root with `cd <repo root>`.
   - Run: `cd <repo root>`
   - Verify: `ls universal_skills` lists the domain directories.
2. Run `python universal_skills/skills/skill-catalog-auditor/scripts/audit_catalog.py universal_skills`.
   - Run: `python universal_skills/skills/skill-catalog-auditor/scripts/audit_catalog.py universal_skills`
   - Verify: It prints a findings summary and exits 0 unless a structural error exists.
3. Produce a reviewable report with `python universal_skills/skills/skill-catalog-auditor/scripts/audit_catalog.py universal_skills --format markdown --output <path>`.
   - Run: `python universal_skills/skills/skill-catalog-auditor/scripts/audit_catalog.py universal_skills --format markdown --output <path>`
   - Verify: The file at `<path>` exists and lists findings per skill path.
4. Triage each reported path with `grep -n "error" <report path>` and fix errors before warnings.
   - Run: `grep -n "error" <report path>`
   - Verify: Every error is fixed or has a written reason.
5. Re-run with `--fail-on warning` after fixes.
   - Run: `--fail-on warning`
   - Verify: It exits 0, and regenerate `.bumpversion.cfg` if any `SKILL.md` was added or removed.

## Outputs

- It exits 0, and regenerate `.bumpversion.cfg` if any `SKILL.md` was added or removed.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `ls universal_skills` lists the domain directories | Stop, read the output of `cd <repo root>`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: It prints a findings summary and exits 0 unless a structural error exists | Open the path in the finding, fix that contract, and re-run the audit |
| Step 3 fails | The check did not hold: The file at `<path>` exists and lists findings per skill path | Open the path in the finding, fix that contract, and re-run the audit |
| Step 4 fails | The check did not hold: Every error is fixed or has a written reason | Stop, read the output of `grep -n "error" <report path>`, fix the input it names and run the step again. |
| Step 5 fails | The check did not hold: It exits 0, and regenerate `.bumpversion.cfg` if any `SKILL.md` was added or removed | Stop, read the output of `--fail-on warning`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Audit exits non-zero | A structural error exists, such as a duplicate name, bad DAG dependency or broken link | Open the path in the finding, fix that contract, and re-run the audit |
| The skill count looks too high | Nested `assets/` templates or `skill_graphs/` were counted | Confirm the run targets `universal_skills`, since those folders are excluded by design |
| Warnings flag short skills as weak | The advisory check misjudges complete skills | Review each path and leave complete skills alone rather than padding them |
| `--output` fails | The target directory does not exist | Create it with `mkdir -p <dir>` and re-run |

## Interpret findings

- Treat `error` findings as broken contracts: invalid metadata, duplicate names,
  bad DAG dependencies, missing workflow execution/team layers, placeholder-only
  workflows, or broken local links.
- Treat `warning` findings as review prompts: weak trigger descriptions, oversized
  bodies, team drift, ambiguous workflow components, or workflow-like atomic
  skills.
- Review every reported path before changing it. Some short skills are complete;
  some long skills correctly route to progressive references.

## Apply ownership rules

- Keep cross-platform, reusable atomic capabilities in `universal_skills/<domain>/`.
- Put ordered compositions in `universal_skills/<domain>-workflows/` and reference
  atomic skills or one explicit MCP tool per step.
- Put package- or platform-owned operations in that package's
  `<module>/skills/<name>/` and expose them through
  the `scion_sdk.connector` entry point. Keep a universal workflow only when it
  genuinely composes capabilities across packages.

## Verify changes

Re-run the auditor, `python scripts/check_atomicity.py --strict`, the workflow
compiler tests, and the cross-agent portability checks. Regenerate
`.bumpversion.cfg` after adding or removing any `SKILL.md`.
