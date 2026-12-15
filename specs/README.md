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

- [`US-ECOSYSTEM-BOOTSTRAP`](ecosystem-bootstrap/spec.md) — Self-deploying bootstrap workflow.
- [`US-ECOSYSTEM-STANDARDIZER`](ecosystem-standardizer/spec.md) — Unified ecosystem standardization with drift report and scorecards.
- [`US-EFFICIENT-MODE`](efficient-mode/spec.md) — Ultra-compressed communication mode.
- [`US-EMAIL-CAMPAIGN-BUILDER`](email-campaign-builder/spec.md) — Draft and preflight review-ready email campaign copy.
- [`US-EMPLOYEE-ONBOARDING`](employee-onboarding/spec.md) — Full employee onboarding pipeline (I-9, W-4, payroll, benefits, provisioning).
- [`US-EUNOMIA-POLICY-MANAGER`](eunomia-policy-manager/spec.md) — Manage Eunomia authorization policies for MCP fleet.
- [`US-FACTOR-HYPOTHESIS-EXTRACTOR`](factor-hypothesis-extractor/spec.md) — Convert audited finance papers into testable factor hypotheses.
- [`US-FIGMA`](figma/spec.md) — Import Figma assets, tokens, components, and motion into HyperFrames.
- [`US-FIND-SKILLS`](find-skills/spec.md) — Discover and rank skills for a task.
- [`US-FRETRADE-EXECUTOR`](freqtrade-executor/spec.md) — Execute paper-trading algorithms via freqtrade.
- [`US-FULL-ECOSYSTEM-HEALTH`](full-ecosystem-health/spec.md) — End-to-end ecosystem health check across all layers.
- [`US-FULL-INFRA-HEALTH-CHECK`](full-infra-health-check/spec.md) — Consolidated multi-signal fleet health snapshot.
- [`US-FULL-INFRASTRUCTURE-DISCOVERY`](full-infrastructure-discovery/spec.md) — Infrastructure topology discovery pipeline.
- [`US-GATES-AND-CODE-PLACEMENT`](gates-and-code-placement/spec.md) — Quality gate enforcement and code placement rules.
- [`US-GIT-IN-SHARED-REPOS`](git-in-shared-repos/spec.md) — Safe git operations in multi-worktree repositories.
- [`US-GITHUB-ISSUE-SDD-PLANNER`](github-issue-sdd-planner/spec.md) — Retrieve GitHub issues and generate SDD specifications.
- [`US-GITLAB-REPOSITORY-SEEDER`](gitlab-repository-seeder/spec.md) — Provision GitLab repositories with tokens and seed files.
- [`US-GOOGLE-WORKSPACE`](google-workspace/spec.md) — Interact with Gmail, Calendar, Chat, Docs, Drive, Sheets, Slides.
- [`US-HARDWARE-PROFILE-SWEEP`](hardware-profile-sweep/spec.md) — Collect CPU, memory, disk, GPU across nodes.
- [`US-HARDWARE-SWEEP`](hardware-sweep/spec.md) — OS and hardware information sweep.
- [`US-HOST-DISK-RECLAIMER`](host-disk-reclaimer/spec.md) — Discover disk usage and safely reclaim space.
- [`US-HOST-DOCTOR`](host-doctor/spec.md) — Onboard-diagnose a host and remediate under gate.
- [`US-HOST-HARDWARE-INVENTORY`](host-hardware-inventory/spec.md) — Consolidated hardware profile and utilization inventory.
- [`US-HOST-PROCESS-INSPECTOR`](host-process-inspector/spec.md) — Read-only host process inspector for slow/hot machines.
- [`US-HOST-RESOURCE-SAMPLER`](host-resource-sampler/spec.md) — Gather CPU, memory, disk, and load average across hosts.
- [`US-HOST-UPKEEP`](host-upkeep/spec.md) — Track patch cadence, backups, certificates, and incidents.
- [`US-HYPERFRAMES`](hyperframes/spec.md) — Render HTML to video with HyperFrames.
- [`US-HYPERFRAMES-CLI`](hyperframes-cli/spec.md) — HyperFrames CLI: scaffold, check, edit, preview, render, share.
- [`US-HYPERFRAMES-REGISTRY`](hyperframes-registry/spec.md) — Find and install 450+ ready-made HyperFrames blocks.
- [`US-INTERACTIVE-EXPLAIN`](interactive-explain/spec.md) — Generate interactive HTML/JS code explanations.

- [`US-INTERNAL-COMS`](internal-comms/spec.md) — Create internal communications: all-hands, announcements, memos, agendas.
- [`US-ISSUE-TRIAGE`](issue-triage/spec.md) — Triage issues through a state machine driven by triage roles.
- [`US-JUPYTER-NOTEBOOK`](jupyter-notebook/spec.md) — Create and scaffold Jupyter notebooks.
- [`US-K8S-NODE-ROLLING-UPDATE`](k8s-node-rolling-update/spec.md) — Rolling OS updates across a Kubernetes cluster.
- [`US-KNOWLEDGE-ASSIMILATION`](knowledge-assimilation/spec.md) — Push-based knowledge assimilation from X, ScholarX, and GitHub.
- [`US-KNOWLEDGE-CURATOR`](knowledge-curator/spec.md) — Scheduled knowledge curation agent.
- [`US-KNOWLEDGE-FLAG`](knowledge-flag/spec.md) — Flag missing or wrong knowledge.
- [`US-AGENT-TRACE-QUERIES`](langfuse-agent-tracer/spec.md) — Query agent-tracing sessions and traces for debugging.
- [`US-LEGAL-COMPLIANCE`](legal-compliance/spec.md) — Legal compliance review including statute research and compliance validation.
- [`US-LOCAL-CONTAINER-TROUBLESHOOTER`](local-container-troubleshooter/spec.md) — Scan local containers and remediate failures.
- [`US-MACRO-INDICATOR-TRACKER`](macro-indicator-tracker/spec.md) — Locate and ingest macroeconomic indicator releases.
- [`US-MANUAL-TESTING-ENHANCED`](manual-testing-enhanced/spec.md) — Enhanced manual testing workflows.
- [`US-MARKET-DATA-INGESTION`](market-data-ingestion/spec.md) — Ingest, validate, and profile quantitative market data.
- [`US-MARKET-MICROSTRUCTURE-ANALYSIS`](market-microstructure-analysis/spec.md) — Audit order book snapshots and compute VPIN metrics.
- [`US-MARKET-MICROSTRUCTURE-SURVEILLANCE`](market-microstructure-surveillance/spec.md) — Defensive market-surveillance pipeline.
- [`US-MARKET-REGIME-REPORT`](market-regime-report/spec.md) — Backtest regime-classification factors and render report.
- [`US-MARP-PRESENTATIONS`](marp-presentations/spec.md) — Create professional Marp presentation slides using Markdown.
- [`US-MAX-DRAWDOWN-RECOVERY`](max-drawdown-recovery/spec.md) — Backtest drawdown episodes and run debate on recovery hypotheses.
- [`US-MCP-CLIENT`](mcp-client/spec.md) — Universal MCP client for connecting to any MCP server.
- [`US-MCP-CLIENT-ONBOARDER`](mcp-client-onboarder/spec.md) — Onboard, scope, and revoke MCP multiplexer clients.
- [`US-MCP-ENDPOINT-OIDC-TLS-HARDENING`](mcp-endpoint-oidc-tls-hardening/spec.md) — Enforce OIDC and TLS on MCP endpoints.
- [`US-MCP-INSTALLER`](mcp-installer/spec.md) — Install and merge MCP config for supported clients.
- [`US-MCP-SERVICE-SECRET-ONBOARDING`](mcp-service-secret-onboarding/spec.md) — Onboard MCP service auth secrets.
- [`US-MEDIA-USE`](media-use/spec.md) — Get or make media for HyperFrames videos (music, SFX, images, voice, avatar, grades).
- [`US-MEDULLA-DEVELOPMENT`](medulla-development/spec.md) — Develop inside the medulla Rust engine without sprawl.
- [`US-MEME-FACTORY-PIPELINE`](meme-factory-pipeline/spec.md) — Draft meme caption and render visual composition.
- [`US-MERMAID-DIAGRAMS`](mermaid-diagrams/spec.md) — Create software diagrams using Mermaid syntax.
- [`US-MICROSTRUCTURE-TRADING-LOOP`](microstructure-trading-loop/spec.md) — Full KG-driven microstructure trading loop.
- [`US-ML-CLASSIFICATION-PROJECT`](ml-classification-project/spec.md) — Build XGBoost/ML classification portfolio project.
- [`US-MULTI-EXCHANGE-ARBITRAGE`](multi-exchange-arbitrage/spec.md) — Scan and execute multi-exchange arbitrage.
