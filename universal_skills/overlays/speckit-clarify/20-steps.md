---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The prerequisites script returns no JSON | The feature branch or directory is not set up | Run `speckit-specify` first, or pass the feature directory explicitly and re-run the script |
| An answer contradicts an earlier spec statement | The old statement was kept next to the new one | Replace the earlier text instead of appending, then re-run the checklist validation |
| The landing gate still finds a `[NEEDS CLARIFICATION: ...]` marker | A marker was left in `spec.md` or `requirements.md` | Resolve it, delete the marker, and confirm with `grep -rn 'NEEDS CLARIFICATION' specs/<stable-id>/` |
