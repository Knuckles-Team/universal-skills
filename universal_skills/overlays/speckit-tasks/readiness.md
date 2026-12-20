---
mode: append
---
## Refuse a spec that is not READY (US-SPECREADY-R001.4)

Before you plan, run `PIPELINES_READINESS_BLOCKING=1 pipelines-hook spec-standard` and read the `READY-*` lines for this spec. If any line names this spec, stop and refuse: print the lines, name the `spec-readiness` step that closes each, and write no `tasks.md`.
