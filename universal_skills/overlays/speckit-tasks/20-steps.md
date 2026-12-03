---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `setup-tasks.sh` is absent | `.specify/scripts/` is missing | Derive `FEATURE_DIR` from the repository root and the stable ID, and read `.specify/templates/tasks-template.md` directly |
| A task has no requirement row ID | The task was written from the plan alone | Add the owning `<ROW-ID>` from `spec.md`, or delete the task if no row owns it |
| A task has no file path | The description was left abstract | Name the exact file the task edits, as in `src/<path>`, and mark `[P]` only when files differ |
