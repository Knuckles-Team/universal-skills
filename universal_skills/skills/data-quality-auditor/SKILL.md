---
name: data-quality-auditor
description: >-
  Validate CSV, TSV, JSON, or JSON Lines data against an explicit JSON rule set and
  emit a redacted, machine-readable pass/fail report. Use when checking required
  columns, nullability, uniqueness, types, ranges, allowed values, or row-count
  expectations before analysis or ingestion. Do not use to repair data or infer
  unstated business rules.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '9c8cf7f5f2ada14047c7d928054663dd0d880f13d31b9b504b5f69c97636f4d3'
  version: '1.9.0'
  author: Knuckles-Team
  domain: data
  skill_type: skill
  tags: [data, quality, validation, schema, rules, csv, json]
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

<!-- spec:begin -->
## Goal

Validate CSV, TSV, JSON, or JSON Lines data against an explicit JSON rule set and emit a redacted, machine-readable pass/fail report.

## Steps

1. Review the rule file and the authorization for the dataset. Run `python -c "import json;print(list(json.load(open('quality-rules.json'))))"`.
   - Run: `python -c "import json;print(list(json.load(open('quality-rules.json'))))"`
   - Verify: Only supported rule keys appear.
2. Run the validator. Run `python scripts/validate_dataset.py data.csv --rules quality-rules.json --output report.json`.
   - Run: `python scripts/validate_dataset.py data.csv --rules quality-rules.json --output report.json`
   - Verify: The command finishes and writes `report.json`.
3. Read the exit status and report. Run `echo $?` and `python -c "import json;print(json.load(open('report.json')))"`.
   - Run: `echo $?`
   - Verify: A nonzero exit corresponds to listed violations.
4. Summarize violations by rule with counts and row numbers. Run `grep -n "row" report.json`.
   - Run: `grep -n "row" report.json`
   - Verify: No raw failing values are quoted in the summary.

## Outputs

- No raw failing values are quoted in the summary.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Only supported rule keys appear | Fix to the supported keys listed above and rerun |
| Step 2 fails | The check did not hold: The command finishes and writes `report.json` | Fix to the supported keys listed above and rerun |
| Step 3 fails | The check did not hold: A nonzero exit corresponds to listed violations | Report the violations with row numbers; do not repair data, and use `--warn-only` only when a non-blocking audit was requested |
| Step 4 fails | The check did not hold: No raw failing values are quoted in the summary | Stop, read the output of `grep -n "row" report.json`, fix the input it names and run the step again. |
<!-- spec:end -->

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
