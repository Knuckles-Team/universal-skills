---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| `check --json` reports a rule violation | A clip lacks timing attributes or tweens `display` | Apply the `Fix:` line it prints, then re-run `npx hyperframes check --json` until it is clean |
| Fonts render in the wrong family | The family is not a bundled font | Add `@font-face` to a file under `assets/fonts/`, as `references/format.md` describes |
| The render length is wrong | The root `data-duration` does not match the plan | Set the root `data-duration` in seconds and re-run `check` |
