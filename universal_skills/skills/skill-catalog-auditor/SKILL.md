---
name: skill-catalog-auditor
domain: agent-tools
skill_type: skill
description: >-
  Audit a skill catalog for routing quality, atomicity, workflow DAG integrity, placeholder content, team-config drift, broken resource links, and taxonomy consistency. Use when reviewing all SKILL.md files in a repository, deciding which skills to refine or retire, checking a catalog migration, or producing a complete per-skill quality report for canonical catalog entries.
license: MIT
tags: [skills, audit, catalog, quality, atomicity, workflows]
metadata:
  spec_digest: '0b2d760d6fa7ffad1c76674b072669c31586ffc51dc6792be65ec386f1c9dbab'
  version: '1.7.0'
  author: Knuckles-Team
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

## Steps

1. Change to the universal-skills repository root with `cd <repo root>`. Verify that `ls universal_skills` lists the domain directories.
2. Run `python universal_skills/skills/skill-catalog-auditor/scripts/audit_catalog.py universal_skills`. Verify that it prints a findings summary and exits 0 unless a structural error exists.
3. Produce a reviewable report with `python universal_skills/skills/skill-catalog-auditor/scripts/audit_catalog.py universal_skills --format markdown --output <path>`. Verify that the file at `<path>` exists and lists findings per skill path.
4. Triage each reported path with `grep -n "error" <report path>` and fix errors before warnings. Verify that every error is fixed or has a written reason.
5. Re-run with `--fail-on warning` after fixes. Verify that it exits 0, and regenerate `.bumpversion.cfg` if any `SKILL.md` was added or removed.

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

<!-- spec:begin -->
## Goal

Audit a skill catalog for quality and integrity

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
