---
mode: append
---
## Readiness check (US-SPECREADY-R001.5)

Run `PIPELINES_READINESS_BLOCKING=1 pipelines-hook spec-standard` and report each `READY-*` finding for the spec by hook ID, row and section. A spec is not verified while one remains or while `## Review` has no independent reviewer.
