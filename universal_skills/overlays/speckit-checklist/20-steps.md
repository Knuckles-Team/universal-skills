---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| The script fails with a missing spec | No feature spec exists yet | Run `speckit-specify` first, then re-run the script |
| Items test the code instead of the requirements | The checklist was written as a test plan | Rewrite each item as a question about requirement clarity, completeness or measurability |
| An unchecked item blocks the gate | The requirement gap is real | Fix the spec for that item, then tick it, and name the fix in the item note |
