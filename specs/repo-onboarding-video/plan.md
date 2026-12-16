# US-VIDEO — Plan: repo onboarding video

**Branch**: `oc/explainer-video` · **Spec**: [spec.md](spec.md) · **Inputs**: Design: none needed (documentation asset); Requirements: [requirements.md](requirements.md)

## Summary

This feature adds the repository onboarding video: committed scene sources,
a bound contract test and the release-asset hosting seam. The voice model
and the hosting rule live in pipelines (the ecosystem-pages-parity family);
this repository commits sources, the digest record and the README embed.

## Technical Context

**Language/Version**: JSON sources; the bound test follows the repository's own test tooling.
**Primary Dependencies**: none beyond the test tooling; the render is the explainer-video production skill's offline render.
**Storage**: N/A — the sources are committed JSON documents.
**Testing**: the repository's own suite runs the bound contract test.
**Target Platform**: the repository's release assets and the repository's test suite.
**Project Type**: documentation and onboarding asset inside an existing repository.
**Performance Goals**: none beyond the suite's; the render cost is the production skill's concern.
**Constraints**: narration stays inside 60-120 s and the sentence ceilings the success criteria of the spec name; no private content in public surfaces.
**Scale/Scope**: one video per repository release line.

## Constitution Check

_No violation. The change adds documentation and one test; it touches no engine
code, no wire contract and no credential. The video renders fully offline; the
hosting path publishes release assets and never rides a Pages artifact._

## Project Structure

### Documentation (this feature)

```text
specs/repo-onboarding-video/
docs/video/
```

### Source Code (this feature)

```text
tests/test_repo_video_doc.py   # the bound contract test
README.md                                              # the release-asset embed block
```

**Structure Decision**: the family owns the repository's onboarding video; the
render and the hosting rule are pipelines', cited, not copied. No second owner
of a capability: pass.

## Complexity Tracking

> No constitution violation needs justification.
