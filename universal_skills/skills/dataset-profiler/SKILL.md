---
name: dataset-profiler
description: >-
  Produce a read-only structural and statistical profile of CSV, TSV, JSON, or
  JSON Lines data without emitting raw field values. Use when onboarding an unknown
  dataset, checking its shape, measuring nulls and cardinality, inferring column
  types, or creating evidence for downstream quality rules. Do not use to modify,
  clean, validate against business rules, or upload the dataset.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '7cfce0f45319b9349a719fc14470cd3575638280587cb9b8ea8b2928be86eeb8'
  version: '1.9.0'
  author: Knuckles-Team
  domain: data
  skill_type: skill
  tags: [data, profiling, schema, statistics, csv, json]
---

# Dataset Profiler

Profile a local dataset without changing it or exposing example values.

```bash
python scripts/profile_dataset.py path/to/data.csv
python scripts/profile_dataset.py data.jsonl --limit 50000 --output profile.json
```

The script supports CSV, TSV, top-level JSON objects or arrays of objects, JSONL,
and NDJSON. It reports a SHA-256 fingerprint, row count, observed columns, nulls,
type distribution, bounded distinct count, numeric range/mean, and string-length range.

<!-- spec:begin -->
## Goal

Produce a read-only structural and statistical profile of CSV, TSV, JSON, or JSON Lines data without emitting raw field values.

## Steps

1. Confirm the dataset is local and its format is supported. Run `ls -l path/to/data.csv` and `head -c 300 path/to/data.csv`.
   - Run: `ls -l path/to/data.csv`
   - Verify: It is CSV, TSV, JSON, JSONL, or NDJSON.
2. Run the profile with a limit for large inputs. Run `python scripts/profile_dataset.py data.jsonl --limit 50000 --output profile.json`.
   - Run: `python scripts/profile_dataset.py data.jsonl --limit 50000 --output profile.json`
   - Verify: `profile.json` exists.
3. Check fingerprint and sampling. Run `python -c "import json;d=json.load(open('profile.json'));print(list(d))"`.
   - Run: `python -c "import json;d=json.load(open('profile.json'));print(list(d))"`
   - Verify: The SHA-256, row count, and columns are present and that sampling is recorded if `--limit` was used.
4. Store the profile according to the dataset's classification. Run `grep -c "@" profile.json`.
   - Run: `grep -c "@" profile.json`
   - Verify: No raw values leaked into the report.

## Outputs

- No raw values leaked into the report.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: It is CSV, TSV, JSON, JSONL, or NDJSON | Convert to JSONL of flat objects or an array of objects, then rerun |
| Step 2 fails | The check did not hold: `profile.json` exists | Rerun with `--limit` and note that the profile is sampled |
| Step 3 fails | The check did not hold: The SHA-256, row count, and columns are present and that sampling is recorded if `--limit` was used | Stop, read the output of `python -c "import json;d=json.load(open('profile.json'));print(list(d))"`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: No raw values leaked into the report | Stop, read the output of `grep -c "@" profile.json`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Script stops on a malformed record | Input has invalid rows | Report the location, ask the owner to fix the data; do not drop rows silently |
| Memory or runtime too high | Dataset too large | Rerun with `--limit` and note that the profile is sampled |
| Unsupported format error | Nested or unsupported JSON | Convert to JSONL of flat objects or an array of objects, then rerun |

## Safety and interpretation

- Keep raw values out of the report; cardinality and ranges can still be sensitive,
  so store profiles according to the source dataset's classification.
- Use `--limit` for very large inputs and record that the result is sampled.
- Treat inferred types as observations, not a business schema.
- Stop on malformed records rather than silently dropping them.
- Use `data-quality-auditor` when explicit rules determine pass or fail.
