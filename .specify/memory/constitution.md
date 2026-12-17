# Universal skills constitution

This repository inherits the [organization constitution](https://github.com/Knuckles-Team/pipelines/blob/main/.specify/memory/constitution.md) version 1.6.0. Every article of that constitution applies here. This file adds only the rules and limits of this repository.

**Inherits**: organization constitution v1.6.0 | **Version**: 1.0.0 | **Ratified**: 2026-10-31 | **Last amended**: 2026-10-31

## Organization standards

- [Spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md): one owning spec per capability, computed states, `Spec:` trailers.
- [Ecosystem boundaries](https://github.com/Knuckles-Team/pipelines/blob/main/reference/ecosystem-boundaries.md): which repository owns which requirement.
- [Wording standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/ste.md): sentences of 20 words or fewer, with `must`, `should`, or `may`.

## Repository articles

### R-I. A skill is atomic and portable

Each skill does one job, has valid portable frontmatter and a clear trigger. Skill content is free of private data.

**Enforced by:** Pre-commit hooks `check-atomicity`, `check-frontmatter-portability`, `skill-catalog-structure` and `secrets`.

**Plan check:** Does the skill do one job, with portable frontmatter and no private data?

### R-II. Paths are legal on every platform

Tracked paths stay within the path and name length limits below and hold no character that is illegal on a supported platform.

**Enforced by:** Pre-commit hook `check-path-portability` (`scripts/check_path_portability.py`).

**Plan check:** Do all new paths stay within the length limits?
