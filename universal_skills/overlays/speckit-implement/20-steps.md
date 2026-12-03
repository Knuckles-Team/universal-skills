---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The prerequisites script fails | `tasks.md` is missing | Run `speckit-tasks` first, then re-run the script |
| A checklist item is unchecked | A requirement gap is still open | Stop, ask the user whether to proceed, or fix the gap in the spec before coding |
| A task fails midway | A dependency or test is broken | Fix the cause, keep the task unticked, and re-run its test with the repository test command before continuing |
| The gate rejects the commit | The `Spec:` trailer is missing or a test is unbound | Add `Spec: <IDs>` directly above the `Co-Authored-By:` trailer and bind the test with `# spec: <ID>` |
