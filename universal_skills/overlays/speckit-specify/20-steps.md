---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `pipelines-hook spec new` refuses the part | No `--part`, or a part outside this repository | Run `pipelines-hook spec parts` and pass a listed part, or a new child of the top-level part with `--label` |
| More than 3 clarification markers remain | Gaps were left open instead of guessed | Replace each low-impact marker with a reasonable default recorded under Assumptions, and keep only scope, security and user-experience questions |
| The spec names frameworks or databases | Implementation detail leaked into success criteria | Rewrite each hit as a measurable, technology-agnostic outcome and re-check with the quality checklist |
