# US-CLOUDFLARE-DEPLOY — Deploy to Cloudflare Workers and Pages

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/cloudflare-deploy/`
Part: skills.library — Skill library
Depends-on: wrangler CLI, Cloudflare API.
Code: `tests/test_cloudflare_deploy.py`

## User Scenarios & Testing

### User Story 1 - Authenticate and deploy to Cloudflare (Priority: P1)

A developer needs to deploy applications and infrastructure to Cloudflare using Workers, Pages, and related platform services. The workflow authenticates with wrangler, picks the product, validates configuration, deploys, and smoketests the live deployment.

**Acceptance Scenarios**.

1. **Given** a project to deploy, **When** the developer loads cloudflare-deploy, **Then** it confirms authentication (wrangler whoami, names expected account), picks the product (Workers or Pages), validates configuration (wrangler deploy --dry-run, exits 0), deploys (wrangler deploy or wrangler pages deploy, prints deployment URL), and smoketests the live deployment (curl -sI returns 200).

### User Story 2 - Enforce authentication check (Priority: P1)

The workflow must verify Cloudflare authentication before any deploy.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads Step 1, **Then** it finds the explicit "Confirm Cloudflare authentication before any deploy" requirement.

## Edge Cases

- Authentication fails: follow wrangler login or set CLOUDFLARE_API_TOKEN.
- Dry run fails: fix configuration and retry.
- Smoketest fails: retry with different URL or wait longer.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-CLOUDFLARE-DEPLOY-R001`, `US-CLOUDFLARE-DEPLOY-R001.1` to `.5`.
- **FR-002**: The workflow enforces authentication check before deploy. Rows: `US-CLOUDFLARE-DEPLOY-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-CLOUDFLARE-DEPLOY-R003`.

## Success Criteria

- **SC-001**: The workflow authenticates, validates, deploys, and smoketests. Rows: `US-CLOUDFLARE-DEPLOY-R001.1` through `.5`.
- **SC-002**: Authentication is confirmed before deployment. Rows: `US-CLOUDFLARE-DEPLOY-R002`.

## Assumptions

- wrangler CLI is installed and accessible.
- Cloudflare API access is available.
- The project has valid configuration files (wrangler.toml, package.json).

## Why a new spec

No spec owns the cloudflare-deploy skill that deploys to Cloudflare Workers and Pages.

## Scope and interfaces

In scope: the cloudflare-deploy skill and its five steps.

Out of scope: the individual Cloudflare products (Workers, Pages), the wrangler CLI, and the project being deployed.
