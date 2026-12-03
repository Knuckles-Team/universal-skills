---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The prerequisites script fails with a missing file | `tasks.md` or `spec.md` was not generated yet | Run `speckit-tasks` or `speckit-specify` first, then repeat the check |
| Findings flood the report | Low-severity items were listed in full | Cap the table at 50 rows, sort by severity and summarize the overflow |
| A tool or threshold is unavailable | `pipelines-hook` is not installed | Report it as a gap in `analysis.md`, never as a pass |
