---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The template resolver fails | `.specify/scripts/` is absent or a preset layer is broken | Derive the directory from the repository root and the stable ID, and copy the section list from `.specify/templates/spec-template.md` |
| More than 3 clarification markers remain | Gaps were left open instead of guessed | Replace each low-impact marker with a reasonable default recorded under Assumptions, and keep only scope, security and user-experience questions |
| The spec names frameworks or databases | Implementation detail leaked into success criteria | Rewrite each hit as a measurable, technology-agnostic outcome and re-check with the quality checklist |
