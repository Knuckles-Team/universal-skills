# universal-skills specifications

These specs follow the ecosystem [spec standard](https://github.com/Knuckles-Team/pipelines/blob/main/reference/spec-standard.md). One spec owns each capability. A contributor must extend an existing spec before a new one.

## Owner

This repository owns the specs with the ID prefix `US`.

## Local specifications

- [`US-PAGES`](pages/spec.md) — Consolidate published documentation.
- [`US-WEB-RESEARCH`](web-research/spec.md) — Web research skills call the served operation.
- [`US-CONNECTOR-BUILDER`](connector-builder/spec.md) — The connector-builder scaffold builds connectors on SDK components.
- [`US-CONTENT`](catalog-content/spec.md) — The catalog is served by the SDK content convention.
- [`US-SKILL-GRAPH-BUILDER`](skill-graph-builder/spec.md) — The builder distills any source into a skill graph.
- [`US-BUSINESS-ROLES`](business-roles/spec.md) — Business-agnostic workflow skills read the tenant profile and stop at human gates.
- [`US-SPECREADY`](specready/spec.md) — Skills that write a spec by the readiness formula and review it independently.
- [`US-EXPLAINER-VIDEO`](explainer-video/spec.md) — The explainer-video skill produces narrated animated explainer videos with free local defaults.

- [`US-AGENT-WORKFLOWS`](agent-workflows/spec.md) — Manage, dispatch, and orchestrate agents via agent-manager CLI.
- [`US-AGENT-WORKFLOWS-SUBAGENT-DRIVEN-DEVELOPMENT`](agent-workflows-subagent-driven-development/spec.md) — Dispatch subagents per task with two-stage review.
- [`US-AGENTPAY-SDK`](agentpay-sdk/spec.md) — Install and operate the AgentPay SDK for agent-to-agent payments.
- [`US-AGENTS-MD-GENERATOR`](agents-md-generator/spec.md) — Generate AGENTS.md for AI coding agent optimization.
- [`US-AI-RESEARCH-SURVEY`](ai-research-survey/spec.md) — Comprehensive AI research survey with paper search and data science.
- [`US-ALGORITHMIC-ART`](algorithmic-art/spec.md) — Create generative algorithmic art with p5.js.
- [`US-ATLASSIAN-ASSIGNED-ISSUES-MANAGER`](atlassian-assigned-issues-manager/spec.md) — Query, flag, and update assigned Jira issues.
- [`US-AUTOMATED-CREDENTIAL-ROTATION`](automated-credential-rotation/spec.md) — Holistically rotate fleet secrets with OpenBao.
- [`US-AUTOMATED-TEST-RUNNER`](automated-test-runner/spec.md) — Universal automated testing atomic skill.
- [`US-AUTONOMOUS-CONTENT-PIPELINE`](autonomous-content-pipeline/spec.md) — Unattended batch content drafting and readiness review.
- [`US-AUTONOMOUS-RESEARCH-LOOP`](autonomous-research-loop/spec.md) — Run one propose-only golden loop cycle over the KG.
- [`US-BLOG-POST-GENERATOR`](blog-post-generator/spec.md) — Research and draft a review-ready blog post.
- [`US-BRAINSTORMING`](brainstorming/spec.md) — Structured ideation and design before implementation.
- [`US-BRAND-GUIDELINES`](brand-guidelines/spec.md) — Build comprehensive brand identity systems.
- [`US-BRAND-IDENTITY-GENERATOR`](brand-identity-generator/spec.md) — Generate brand identity system and visual mockups.
- [`US-BROWSER-TOOLS`](browser-tools/spec.md) — Browser automation: agent-browser CLI and Playwright E2E tests.
- [`US-C4-ARCHITECTURE`](c4-architecture/spec.md) — Software architecture documentation and decisions.
- [`US-CA-TRUST-PROVISIONER`](ca-trust-provisioner/spec.md) — Bake enterprise CA bundle into host trust stores.
- [`US-CANOPY`](canopy/spec.md) — Arbora's front door: live architecture website and MCP entry point.
- [`US-CANVAS-DESIGN`](canvas-design/spec.md) — Programmatic visual compositions with Canvas and SVG.
- [`US-CAPABILITY-DISCOVERY`](capability-discovery/spec.md) — Probe available capabilities across MCP servers.
- [`US-CITATION-AUDITOR`](citation-auditor/spec.md) — Audit citations for reachability, authority, attribution, and claim support.
- [`US-CLOUDFLARE-DEPLOY`](cloudflare-deploy/spec.md) — Deploy to Cloudflare Workers and Pages.
- [`US-CODE-ENHANCER-WORKFLOW`](code-enhancer-workflow/spec.md) — Parallel code enhancement and multi-domain deep-dive auditing.
- [`US-CODE-WALKTHROUGH`](code-walkthrough/spec.md) — Generate linear codebase walkthroughs.
- [`US-CODEBASE-UNTANGLE`](codebase-untangle/spec.md) — Redesign a tangled repository.
- [`US-COMPARATIVE-ANALYSIS`](comparative-analysis/spec.md) — Multi-modal comparative analysis engine across codebases and research.
- [`US-COMPARATIVE-ANALYSIS-WORKFLOW`](comparative-analysis-workflow/spec.md) — Parallel comparative analysis and innovation extraction.
- [`US-COMPLIANCE-CALENDAR`](compliance-calendar/spec.md) — Track compliance obligations with recurrence, reminders, and evidence.
- [`US-CONFLUENCE-KNOWLEDGE-INGESTER`](confluence-knowledge-ingester/spec.md) — Fetch Confluence pages and ingest into KG.

- [`US-CONSTITUTION-GENERATOR`](charter-generator/spec.md) — Create or update project constitution.md.
- [`US-CONTAINER-FLEET-INSPECTION`](container-fleet-inspection/spec.md) — Fleet-wide Docker Compose/Swarm drift audit report.
- [`US-CONTAINER-HEALTH-CHECK`](container-health-check/spec.md) — Full Docker infrastructure health assessment.
- [`US-CONTENT-DRAFT-WRITER`](content-draft-writer/spec.md) — Write a complete first draft from an approved outline with claim-to-source traceability.
- [`US-CONTENT-OUTLINE-BUILDER`](content-outline-builder/spec.md) — Create a structured, evidence-aware content outline.
- [`US-CONTRACT-ANALYSIS`](contract-analysis/spec.md) — Automated contract analysis pipeline.
- [`US-COPY-EDITOR`](copy-editor/spec.md) — Edit a draft for clarity, coherence, grammar, and style.
- [`US-CREATIVE-MEDIA`](creative-media/spec.md) — Create and manipulate animated GIFs, videos, image conversions.
- [`US-CROSS-ASSET-CORRELATION`](cross-asset-correlation/spec.md) — Collect multi-ticker price data and construct correlation matrices.
- [`US-CUSTOMER-CARE-TRIAGE`](customer-care-triage/spec.md) — Classify, draft replies, and escalate customer messages.
- [`US-DATA-DICTIONARY-BUILDER`](data-dictionary-builder/spec.md) — Create a data dictionary from schema, owner notes, and governance.
- [`US-DATA-QUALITY-AUDITOR`](data-quality-auditor/spec.md) — Validate data against a JSON rule set and emit pass/fail report.
- [`US-DATABASE-ENVIRONMENT-SETUP`](database-environment-setup/spec.md) — Provision the graph store and Postgres environment.
- [`US-DATABASE-TOOLS`](database-tools/spec.md) — Connect to, query, and manage SQL databases.
- [`US-DATASET-PROFILER`](dataset-profiler/spec.md) — Produce read-only structural and statistical profile of data.
- [`US-DATASET-READINESS-ASSESSMENT`](dataset-readiness-assessment/spec.md) — Profile, validate, and produce a data dictionary.
- [`US-DEPENDENCY-MODERNIZER`](dependency-modernizer/spec.md) — Bump PyPI dependencies in pyproject.toml.
- [`US-DEPLOY-OBSERVABILITY-STACK`](deploy-observability-stack/spec.md) — Deploy Prometheus, Grafana, and Loki.
- [`US-DEPLOY-PLATFORM-STACK`](deploy-platform-stack/spec.md) — Deploy infrastructure platform via Portainer.
- [`US-DEPLOYMENT-PLANNER`](deployment-planner/spec.md) — Service placement and deployment blueprints.
- [`US-DEVELOPER-UTILITIES`](developer-utilities/spec.md) — Consolidated developer utilities: formatting, conversion, generation, crypto, networking.
- [`US-DIAGNOSE`](diagnose/spec.md) — Disciplined diagnosis loop for hard bugs and performance regressions.
- [`US-DIETICIAN-AND-CHEF`](dietician-and-chef/spec.md) — Generate meal plans and shopping lists with Mealie.
- [`US-DISK-SPACE-REMEDIATION`](disk-space-remediation/spec.md) — Sample resource utilization and safely reclaim disk space.
- [`US-DOCKER-COMPOSE-DRIFT`](docker-compose-drift/spec.md) — Detect drift and redeploy after operator confirmation.
- [`US-DOCKER-COMPOSE-DRIFT-DETECTOR`](docker-compose-drift-detector/spec.md) — Detect Docker Compose/Swarm configuration drift.
- [`US-DOCKER-COMPOSE-OPERATOR`](docker-compose-operator/spec.md) — Deploy and monitor Docker Compose/Swarm stacks.
- [`US-DOCUMENT-CONVERTER`](document-converter/spec.md) — Bulk convert office documents (.doc, .docx, .pdf) to Markdown.
- [`US-DOCUMENT-TOOLS`](document-tools/spec.md) — Read, edit, analyze, or create PDF, spreadsheet, Word, PowerPoint, and Markdown.
- [`US-EBOOK-COMPILER`](ebook-compiler/spec.md) — Multi-chapter manuscript drafting and compilation.

- [`US-SPECKIT-CONSTITUTION`](speckit-charter/spec.md) — Create or update project constitution.
