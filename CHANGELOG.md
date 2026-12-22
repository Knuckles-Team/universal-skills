# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Skill specs compile into `SKILL.md`, test prompts and per-model overlays with `scripts/compile_skill_spec.py`, which has a `--check` mode and a pre-commit hook (US-CONTENT-R009).
- Skill linters for numbered steps, verification and error recovery, and for stage budgets and key placement (US-CONTENT-R010, US-CONTENT-R011).
- Skills `knowledge-flag`, `skill-friction`, `find-skills`, `knowledge-curator` and `skill-eval-author` (US-CONTENT-R012 to R015).

### Fixed
- The `canopy` skill names the real fields of `agents.run`: `message` and `assistant_profile_ref`.
- The A2A client of `agent-workflows` works with agents that refuse a waiting `message/send`: it sends `blocking: false` with an `Idempotency-Key`, polls until the task ends or `--max-wait` seconds have passed, and prints a reply that arrives as an artifact (US-AGENT-WORKFLOWS-R003).
- The A2A client signs in with a bearer token from `A2A_BEARER_TOKEN` or `A2A_BEARER_TOKEN_FILE`, and `--stream` follows a task with the standard method `tasks/resubscribe` (US-AGENT-WORKFLOWS-R003).

### Changed
- Renamed the `mcp-builder` skill to `connector-builder`. The skill directory, frontmatter name, pyproject extra, CI job, test files and docs carry the new name. The spec IDs migrate from `US-MCP-BUILDER-*` to `US-CONNECTOR-BUILDER-*`. The keys of `.config/spec-legacy-landings.json` migrate with their landing commits. Citations in this file migrate to the new IDs. The retired name joins the retirement set in `tests/test_connector_builder_retirement.py`. No scaffold behavior changes (US-CONNECTOR-BUILDER-R011).

## [1.7.0]

### Changed
- Require `scion-sdk[mcp]>=0.13.0,<0.14`, in the package, the lock, the CI install and the `connector-builder` scaffold (US-CONNECTOR-BUILDER-R011.16). A connector now serves the content digest of its wheel at `connector://release` and the runner checks it against the digest the release pipeline recorded; there is no signing material to carry.

## [1.6.2]

### Fixed
- The connector pack now carries an ontology and SHACL shapes. Since 1.6.0 the package registers as a content-only connector, and the pack it produced held skills only, so an engine refused to attach it (`ATTACH_PACK_SCHEMA_UNAVAILABLE`) and a deployment that requires every provisioned pack to carry shapes could not become ready. `universal_skills/ontology/` now declares the skill catalog, skill documents and skill support files under `https://knuckles-team.github.io/ontology/connector/universal-skills#`, each rolling up to a core class, with SHACL Core shapes (US-CONTENT-R001.4).
- `scripts/gen_bumpversion.py --check` passes again: pinned upstream snapshots under `universal_skills/upstream/` are left byte-identical to their source, and every served skill, including the vendored ones and `codebase-untangle`, is covered by `.bumpversion.cfg`.

### Changed
- Lock `medulla` 3.3.4 and `scion-sdk` 0.11.3.

## [1.6.1]

### Changed
- Release 1.6.1 on `scion-sdk[mcp]>=0.11.2,<0.12`. The 1.6.0 tag was cut before the SDK range landed on main, so its published metadata still required `scion-sdk>=0.7.0,<0.8.0` and pinned consumers to older releases.

## [1.5.2]

### Changed
- Release 1.5.2 on `scion-sdk[mcp]>=0.5.6,<0.6.0` (1.5.0 on PyPI depended on the retired `agent-connector-sdk`). The v1.5.1 tag points at an older commit, so the release is re-cut as 1.5.2.
- The release workflow now runs only on `v*` tags (and manual dispatch) with `require-tag: true`; main pushes run CI only.


### Changed
- **`second-brain-sync` now drives the real one-call sync (W3.9).** Rewired
  the primary flow onto `graph_ingest action="sync_second_brain"` — a single
  call that ingests a notes directory/file with full provenance, extracts
  evidence-spanned facts and typed claims (each PROPOSED into the governed
  `ClaimFlywheel` lifecycle `graph_claims` drives — never silently accepted),
  and scans every new claim against existing graph content, persisting any
  contradiction as a propose-only `:BeliefRevisionProposal` (the exact node
  shape agent-utilities' loop-controller belief-revision pass already writes,
  so existing review tooling picks it up with zero new UI). Documents where
  Nextcloud/Paperless-ngx sources land before this call (their own existing
  connector presets/skills materialize the notes locally first — one reuse
  path, never a new connector). The multi-tool per-source path (PDFs, repos,
  bookmarked pages) is retained under "Larger or non-note sources". Also
  corrected `references/walkthrough.md`'s friction-scan example, which
  documented a `severity: "none"` "corroborating" row the real
  `ContradictionDetector` never emits (it only ever returns a genuine
  detected opposition) — replaced with an accurate contradiction example and
  a full one-call walkthrough (§A) alongside the existing multi-source one
  (§B). See agent-utilities' own CHANGELOG for the underlying
  `sync_second_brain` primitive.
- **Collapsed the overlapping deployment skills into one canonical workflow.** `agent-os-deployment` and `infrastructure-orchestrator` were subsets of `agent-os-genesis` (the day0 superset) — folded `dns-migration-utility` into genesis as a conditional Step 12, preserved `migrate_dns.py` into the `dns-migration-utility` atomic skill, and deleted both redundant workflows (No-Legacy). Unified deployment = `agent-utilities-deployment` (tiny/single-node) + `agent-os-genesis` (enterprise), both composed from shared atomic skills.

### Added
- **The Atomicity Edict (AGENTS.md / STANDARDS.md).** Governing rule: every skill is
  atomic (one purpose / trigger / capability); a skill-workflow is purely the
  topological grouping of atomic skills. Skill-workflows are **dual-mode** — one
  `depends_on` DAG (machine layer for the graph-os orchestrator) plus a rendered
  Claude-executable `## Execution` layer (parallel/after groups) and a graph-os
  delegation footer, so the same workflow runs under Claude *or* graph-os.
- **`scripts/check_atomicity.py` gate** (wired into pre-commit): errors on
  swarm-blocks inside atomic skills, missing/over-long descriptions, workflow DAG
  cycles; advisory on workflow-in-disguise skills (delegating to other atomic
  skills), dual-mode gaps, name≠dir, and flatten-to-Claude name collisions.

### Changed
- **Dual-mode retrofit of all 317 skill-workflows** — each now carries a
  Claude-executable `## Execution` section (parallel groups computed from its DAG)
  + delegation footer, making every workflow installable to and runnable by Claude.
- **`infrastructure-orchestrator` and `agent-os-deployment`** converted from
  atomic skills (they delegated to other atomic skills) into dual-mode
  skill-workflows under `workflows/infra/`.
- **`build_workflow.py validate`** now resolves name-based `depends_on` (slug-matched
  to step components), not just numeric `Step N` references.
- Renamed 3 mis-named `docs/` skill dirs (`subagent-driven-development`,
  `security-threat-model`, `frontend-design`) to avoid flatten-to-Claude collisions.

- **`integration/agent-utilities-source-integration` skill.** One source-parameterized skill that
  drives end-to-end source onboarding into the KG: unified `graph_writeback`, bidirectional
  ServiceNow/ERPNext (CMDB/ERP) sync, and inventory push — replacing the prior per-source
  integration skills.
- **`integration/agent-utilities-process-integration` skill.** Sets up bidirectional
  Camunda + ARIS ↔ Knowledge Graph process integration.
- **`integration/leanix-integration` skill.** Drives the LeanIX KG mirror / delta / backfeed loop
  end-to-end (CONCEPT:KG-2.9), delegating deployment to the database/genesis skills.
- **`agent-os/agent-utilities-deployment` skill.** Full-deployment self-setup that leads with an
  `agent-utilities-doctor` verify step and delegates to the db/vault/genesis skills.
- **`agent-os/database-environment-setup` skill.** Stardog + Apache-AGE (pg-age) ontology→SPARQL→
  consume + backfill provisioning.
- **`core/code-enhancer` CE-039 baseline-aware gate.** "Fail only on new debt" — diffs findings
  against a stored baseline so a build breaks only on newly introduced debt, not pre-existing.
- **`core/code-enhancer` CE-040 minimalism / over-engineering audit domain.** Lazy-first
  (ponytail-style) detection of speculative abstraction and over-engineering.
- **`core/code-enhancer` CE-041 security false-positive filter.** Hard-exclusion rules plus an
  opt-in LLM judge to cut security-scan false positives.
- **`dev-workflows/c4-architecture` Architecture Decisions mode.** ADR authoring, service
  decomposition, and a 4-lens decision-reasoning flow grounded in canonical references.
- **`finance/market_microstructure_surveillance` workflow (CONCEPT:EE-042).** A
  defensive market-surveillance pipeline distilling arXiv:2605.27684: pull a
  trailing order-flow/book window → compute Kyle insider/stealth scores (engine
  `surveillance_risk`, KG-2.20k) → register + backtest the self-weighting
  `MicrostructureSignal` (EE-033) → evaluate the legal-risk quoting posture
  (EE-043) → persist a `SurveillanceSignal` report (KG-2.81). Detection + maker
  adverse-selection protection only; decision-only, never places orders.
- **`research/comparative-analysis` — Lightweight Mode + CA→SDD inner loop.** Optimized the skill
  for repeated code-vs-code innovation extraction. New **Innovation Ledger** artifact bridges
  comparative analysis to SDD, plus six self-testing scripts: `pin_source.py` (CA-017, source
  pin/incremental/cache), `verify_claims.py` (CA-013, marketing-vs-code gate), `parse_concept_registry.py`
  (CA-012, offline Extend-Before-Invent), `score_recommendations.py` (CA-015, leverage/effort/risk +
  build order + success-metric enforcement), `ledger_to_sdd.py` (CA-014, scaffolds `.specify/`
  design/spec/tasks), and `check_wiring.py` (CA-016, runnable ≤3-hop import-graph wiring audit). Added
  `references/innovation_ledger_schema.md` and `references/exploration_return_schema.md`; SKILL.md gains
  a Mode Selection section (Lightweight default vs Deep/KG), an enforced pre-flight, and mode-conditional
  steps. The pipeline is `pin → explore→ledger → verify → score → scaffold-SDD → wiring-audit`.

### Fixed
- `research/comparative-analysis/scripts/check_wiring.py` — **plugin-registration awareness**: a module nothing imports directly but that self-registers via a decorator/registry (`@adaptor`, `register_source`, entry-points, `pkgutil` discovery) is no longer false-flagged as a Wire-First violation (`registered_via_plugin` in the result). Surfaced while auditing self-registering enrichment extractors.
- `research/comparative-analysis/scripts/check_wiring.py` — normalize ledger `target_module`
  paths (repo-root relative, e.g. `pkg/sub/mod.py`) by stripping the `--package` prefix so they
  match the `--root`-relative import-graph keys. Surfaced while dogfooding the memory-os analysis.
- `dev-workflows/diagnose` skill for structured debugging loops.
- `integration/issue-triage` skill for triaging GitHub issues via state machine.
- `system/zoom-out` skill for meta-level architectural reviews.
- `core/efficient-mode` skill for ultra-compressed communication (renamed from caveman).
- `research/research-scanner/scripts/dynamic_scorer.py` — Dynamic KG-aware relevance scoring that auto-detects agent-utilities concepts for taxonomy construction.
- `core/code-enhancer/scripts/analyze_xdg_kg.py` — XDG Knowledge Graph analysis script for deep code quality integration.

### Changed
- **`research/research-scanner`**: now also sweeps open-web & social sources (Hacker News, Reddit,
  X, YouTube, news, web) via the **PulseLink** MCP alongside arXiv/scholarx (Phase 5).
- **`core/code-enhancer`**: dependency-fix **apply** + migration intelligence, plus false-positive
  / rubric tuning; CE-044 analyzer-accuracy fixes (honor gate config, respect `# nosec`, recognize
  language idioms).
- **Skill & MCP installers**: maximum IDE coverage with an `--all-detected` fan-out (install into
  every detected agent tool directory at once).
- **`agent-os` day-0 skill renamed to `agent-os-genesis`** (alias `day0` retained); skills now
  reference `genesis.yaml` + a preflight step and document `--all-detected`.
- **`research/research-scanner`**: Refactored from monolithic `relevance_scanner.py` to an agent-driven workflow. The skill now extracts focus topics from the KG, dynamically builds relevance taxonomies, and orchestrates `scholarx` MCP tools for paper discovery. Updated SKILL.md with step-by-step agentic execution workflow.
- `core/code-enhancer`: Integrated architectural improvement capabilities (deepening opportunities, conversational review). Added `analyze_xdg_kg.py` script.
- `core/session-handoff`: Added multi-session handoff management and KG persistence context.
- `dev-workflows/c4-architecture`: Added KG-native concept traceability integration.
- `dev-workflows/diagnose`: Added structured state machine debugging loop patterns.
- `sdd/task-planner`: Integrated `to-issues` concepts (vertical slicing via tracer bullets, issue tracker syncing).
- `sdd/sdd-implementer`: Added KG-native task persistence and status tracking.
- `sdd/spec-generator`: Added optional issue tracker integration for generated specs.
- `dev-workflows/tdd-methodology`: Added "Horizontal Slices" anti-pattern guidelines.
- `research/brainstorming`: Added "Scrutiny Mode" for relentless requirement interviewing.
- `core/skill-builder`: Added exact description constraints (1024 char limit, structure).
- `research/comparative-analysis`: Expanded cross-domain innovation extraction and KG integration capabilities.
- `agent-tools/agent-package-builder`: Enhanced scaffold template generation for Docker, MCP, and A2A infrastructure.

### Removed
- `research/research-scanner/scripts/relevance_scanner.py` — Replaced by `dynamic_scorer.py` agentic workflow.

### Fixed
- Packaging discovery and package-data exclusions now keep generated build, dist, and
  egg-info trees out of distributions while preserving readiness resources.

## [0.1.58] - 2026-04-29

### Added
- Initial release
