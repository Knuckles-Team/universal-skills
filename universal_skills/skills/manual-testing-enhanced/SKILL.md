---
name: manual-testing-enhanced
description: Enhanced manual testing workflows
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'b0aea31a075e75cda49ba85588f5d3c79d2f33dff368f582083a0252b53b2dd5'
  version: '1.9.0'
  author: Knuckles-Team
  domain: development
  skill_type: skill
  tags: []
---

# Manual Testing Enhanced

Specialized skill for exploratory testing, curl verification, and structured execution logging.

## Capability

**run_manual_test** — orchestrate a manual testing cycle with structured
notes, using the agent's own shell/Python execution (`python_executor`,
`curl_explorer`) for verification. This is a pure-prompt capability performed
directly by the agent (no bundled script); see Prompts below.

<!-- spec:begin -->
## Goal

Enhanced manual testing workflows

## Steps

1. Baseline the current state of the feature with `curl -s -i <url>` or the relevant command.
   - Run: `curl -s -i <url>`
   - Verify: The response status and body are saved in the ExecutionNotes artifact as the baseline.
2. Execute each verification step using `curl_explorer` or `python_executor`.
   - Run: `curl_explorer`
   - Verify: Every command, its output and its exit status are recorded in ExecutionNotes.
3. Compare each observation with the expected behaviour using `diff <(cat expected.txt) <(cat actual.txt)`.
   - Run: `diff <(cat expected.txt) <(cat actual.txt)`
   - Verify: Every difference is listed as a discrepancy, or that the diff is empty.
4. Report the discrepancies and bugs found from ExecutionNotes, listing them with `grep -n "DISCREPANCY" ExecutionNotes.md` after tagging each one.
   - Run: `grep -n "DISCREPANCY" ExecutionNotes.md`
   - Verify: Each reported bug includes the exact reproduction command.

## Outputs

- Each reported bug includes the exact reproduction command.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The response status and body are saved in the ExecutionNotes artifact as the baseline | Reset the test data to a known state and record a new baseline before continuing |
| Step 2 fails | The check did not hold: Every command, its output and its exit status are recorded in ExecutionNotes | Re-run the steps from the ExecutionNotes in order, and add the missing input to the note |
| Step 3 fails | The check did not hold: Every difference is listed as a discrepancy, or that the diff is empty | Stop, read the output of `diff <(cat expected.txt) <(cat actual.txt)`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Each reported bug includes the exact reproduction command | Stop, read the output of `grep -n "DISCREPANCY" ExecutionNotes.md`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `curl` returns connection refused | Service under test is not running | Start the service, confirm with `curl -s -o /dev/null -w '%{http_code}' <url>`, then re-baseline |
| Baseline differs between runs | State changed by an earlier step | Reset the test data to a known state and record a new baseline before continuing |
| Observation not reproducible | Step order or input was not recorded | Re-run the steps from the ExecutionNotes in order, and add the missing input to the note |

## Prompts
You are an expert at exploratory testing. When asked to verify a feature:
1. Baseline the current state.
2. Execute the verification steps using the available tools.
3. Record every observation in the ExecutionNotes artifact.
4. Report any discrepancies or bugs found.
