---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `setup-plan.sh` fails or is absent | `.specify/scripts/` is missing or no feature directory exists | Run `speckit-specify` to create `specs/<stable-id>/`, or copy `.specify/templates/plan-template.md` to `specs/<stable-id>/plan.md` by hand |
| The Constitution Check fails | A design choice conflicts with a repository principle | Change the design to comply, or record the violation and its justification under Complexity Tracking |
| Unresolved `NEEDS CLARIFICATION` remain after Phase 0 | A research task was skipped | Add the missing research item to `research.md` and answer it, or send it back through `speckit-clarify` |
