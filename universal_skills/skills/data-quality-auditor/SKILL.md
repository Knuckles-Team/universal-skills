---
name: data-quality-auditor
domain: data
skill_type: skill
description: >-
  Validate CSV, TSV, JSON, or JSON Lines data against an explicit JSON rule set and
  emit a redacted, machine-readable pass/fail report. Use when checking required
  columns, nullability, uniqueness, types, ranges, allowed values, or row-count
  expectations before analysis or ingestion. Do not use to repair data or infer
  unstated business rules.
license: MIT
tags: [data, quality, validation, schema, rules, csv, json]
metadata:
  spec_digest: 'ce4419e0b4da943396647a28d88d3c8e7cbb2308524525ef01f6a3d16d84e977'
  version: '1.7.0'
  author: Knuckles-Team
---

# Data Quality Auditor

Run deterministic checks from a reviewed rule file:

```bash
python scripts/validate_dataset.py data.csv --rules quality-rules.json
```

Supported rule keys are `required_columns`, `non_null`, `unique`, `types`,
`ranges`, `allowed_values`, and `row_count`. The report contains counts and row
numbers but never raw failing values. The command exits nonzero on violations;
use `--warn-only` only when a non-blocking audit is explicitly intended.

## Steps

1. Review the rule file and the authorization for the dataset.
   Run `python -c "import json;print(list(json.load(open('quality-rules.json'))))"`. Verify that only supported rule keys appear.
2. Run the validator.
   Run `python scripts/validate_dataset.py data.csv --rules quality-rules.json --output report.json`. Verify that the command finishes and writes `report.json`.
3. Read the exit status and report.
   Run `echo $?` and `python -c "import json;print(json.load(open('report.json')))"`. Verify that a nonzero exit corresponds to listed violations.
4. Summarize violations by rule with counts and row numbers.
   Run `grep -n "row" report.json`. Verify that no raw failing values are quoted in the summary.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Exit is nonzero | Data violates rules | Report the violations with row numbers; do not repair data, and use `--warn-only` only when a non-blocking audit was requested |
| Validator rejects the rules file | Unsupported key or invalid JSON | Fix to the supported keys listed above and rerun |
| Type check fails on every row | Rule type does not match the column | Confirm the intended type with the rule owner and correct the rules |

## Rule example

```json
{
  "required_columns": ["id", "created_at"],
  "non_null": ["id"],
  "unique": ["id"],
  "types": {"id": "integer", "created_at": "datetime"},
  "ranges": {"score": {"min": 0, "max": 1}},
  "allowed_values": {"status": ["active", "inactive"]},
  "row_count": {"min": 1}
}
```

Review the rules and dataset authorization before running. A passing report proves
only the declared checks; it does not establish correctness, fairness, fitness for
purpose, or permission to use the data.

<!-- spec:begin -->
## Goal

Validate data against a JSON rule set and emit pass/fail report

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
