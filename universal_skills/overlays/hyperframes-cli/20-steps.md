---
mode: append
---
<!-- spec:begin -->
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Chrome is missing or will not start | The browser was never installed | Run `npx hyperframes browser ensure`, and gate on `.ok` from `npx hyperframes doctor --json` |
| A timeline edit is refused | The clip would overlap a neighbour or end past its composition | Use `--overwrite`, move the neighbour first, or raise the root `data-duration` |
| `capture` writes `BLOCKED.md` | The site refused the capture | Take nothing from the partial files and re-run `capture` into a new `-o` folder |
| The disk is tight | Old renders and caches piled up | Run `npx hyperframes clean --dry-run` and then `clean`, and never delete `.hyperframes` |
