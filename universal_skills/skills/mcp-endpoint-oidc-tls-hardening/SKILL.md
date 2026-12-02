---
name: mcp-endpoint-oidc-tls-hardening
skill_type: workflow
description: >-
  Enforce OIDC bearer validation and verified TLS on a Kubernetes-hosted MCP
  endpoint using AgentConfig identity, deployment, certificate, trust, and
  verifier profile references. Use when an MCP listener must reject anonymous or
  wrong-audience calls and serve through a trusted HTTPS endpoint. Do not use to
  create or rotate an OIDC client, store raw credentials, or bypass certificate
  verification.
domain: infrastructure-workflows
agent: infrastructure_operator
team_config:
  name: infrastructure_ops_team
  task_pattern: apply profile-driven OIDC resource-server and TLS enforcement to an MCP endpoint
  execution_mode: sequential
  specialist_ids:
    - config-agent
    - identity-agent
    - deployer-agent
    - tls-agent
    - verify-agent
    - evidence-agent
  tool_assignments:
    config-agent: [graph_configure]
    identity-agent: [tun_tm_remote]
    deployer-agent: [cnt_cm_k8s_config]
    tls-agent: [cnt_cm_k8s_config]
    verify-agent: [tun_tm_remote]
    evidence-agent: [graph_write]
tags: [oidc, jwt, tls, mcp, hardening, bearer-auth, kubernetes]
concept: CONCEPT:INFRA-001
requires:
  - arbora
  - tunnel-manager-mcp
  - container-manager-mcp
metadata:
  spec_digest: '6b3e29c1e575ce5ce5d9012f4295391c24a9ab9facf95d2c165aee371a72001c'
  version: '1.7.0'
---

# MCP endpoint OIDC and TLS hardening

**CONCEPT:INFRA-001**

Compose six exact MCP operations. All environment values remain in AgentConfig or
the referenced providers. Workflow inputs and retained evidence contain opaque
reference names and digests only.

## Runtime inputs

Require these named references:

- `oidc_resource_server_profile_ref`: issuer, discovery/JWKS source, accepted
  audience, algorithms, clock-skew policy, and claim requirements;
- `endpoint_deployment_ref`: namespace, workload, service, and ingress identity;
- `certificate_profile_ref`: issuer, DNS names, renewal policy, and secret sink;
- `client_trust_profile_ref`: complete CA bundle and runtime trust variables;
- `verification_profile_ref`: bounded issuer, audience, anonymous-call, and TLS
  chain checks;
- `transport_policy_ref`: HTTPS-only cutover or an explicitly bounded migration
  window.

Reject a raw endpoint, realm, audience, hostname, namespace, credential, CA path,
local path, or manifest in the workflow payload. Reject unresolved references and
profiles that disable TLS verification. OIDC client provisioning and secret
rotation are separate governed capabilities and must be complete before this
workflow starts.

## Steps

1. Validate every profile with `graph_configure` `action=config_doctor`. Verify that each referenced profile reports affirmative status and `validated_profile_digests` is recorded.
2. Check the identity provider with `tun_tm_remote` using `verification_profile_ref`. Verify that discovery or JWKS retrieval succeeds with an exact issuer match and `identity_provider_verified` is set.
3. Apply the resource-server settings with `cnt_cm_k8s_config` for `endpoint_deployment_ref`. Verify that the rolled workload converges healthy and `bearer_validation_applied` is set.
4. Materialize certificate and ingress changes with `cnt_cm_k8s_config` per `certificate_profile_ref`. Verify that `certificate_ready` and `tls_route_ready` are true and `trust_profile_digest` is recorded.
5. Run the end-to-end verifier with `tun_tm_remote`. Verify that a valid token succeeds, no token and a wrong-audience token are rejected, and the TLS chain validates.
6. Persist the evidence with `graph_write`. Verify that `hardening_evidence_ref` resolves and holds digests only, with no hostnames or credentials.

### Step 0: validate_profiles [mcp_tool: graph_configure]

Run `action=config_doctor` and require affirmative status for every referenced
identity, deployment, certificate, trust, and verification profile. Record only
profile digests and capability status.

Expected: `validated_profile_digests`

### Step 1: verify_identity_provider [depends_on: Step 0] [mcp_tool: tun_tm_remote]

Run the approved identity-provider check from `verification_profile_ref`. Require
verified discovery metadata or JWKS retrieval, exact issuer matching, an allowed
algorithm set, and a token whose audience satisfies the resource-server policy.
The provider must redact tokens, URLs, claims that identify a principal, and raw
responses.

Expected: `identity_provider_verified`

### Step 2: configure_bearer_validation [depends_on: Step 1] [mcp_tool: cnt_cm_k8s_config]

Apply the resource-server settings from `oidc_resource_server_profile_ref` to the
workload selected by `endpoint_deployment_ref`. The deployment adapter resolves
all concrete values internally. Roll the workload and require healthy convergence.

Expected: `bearer_validation_applied`

### Step 3: configure_tls [depends_on: Step 2] [mcp_tool: cnt_cm_k8s_config]

Materialize the certificate and ingress/service changes named by
`certificate_profile_ref`, and bind client trust through
`client_trust_profile_ref`. Follow `transport_policy_ref`; do not keep plaintext
serving enabled unless that policy authorizes a bounded migration window.

Expected: `certificate_ready, tls_route_ready, trust_profile_digest`

### Step 4: verify_enforcement [depends_on: Step 3] [mcp_tool: tun_tm_remote]

Run the approved end-to-end verifier. Require all of the following:

- a valid token with the configured audience succeeds;
- no token is rejected;
- a wrong-audience token is rejected;
- the full TLS chain validates against the configured trust profile;
- expiry, hostname, and redirect policy match the referenced contracts.

Fail closed on an ambiguous result. Do not use insecure client flags or retain
tokens, endpoints, certificate subjects, local trust paths, or response bodies.

Expected: `enforcement_verified`

### Step 5: persist_outcome [depends_on: Step 4] [mcp_tool: graph_write]

Persist the workflow status, profile digests, policy decisions, bounded aggregate
checks, and timestamps. Never persist environment values, identities, credentials,
hostnames, addresses, namespaces, local paths, or certificate material.

Expected: `hardening_evidence_ref`

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| config_doctor reports a missing profile | A referenced profile is unresolved | Create or correct the named profile in AgentConfig, and repeat `config_doctor` before touching the workload |
| Wrong-audience token is accepted | Audience policy not applied | Roll back the deployment change, fix `oidc_resource_server_profile_ref` audience, and redeploy via `cnt_cm_k8s_config` |
| TLS chain fails validation | Incomplete CA bundle in the trust profile | Add the missing CA to `client_trust_profile_ref` and re-apply the TLS step, never disabling verification |

## Safety invariants

- Never create, rotate, display, or persist a client secret in this workflow.
- Never disable TLS verification or weaken hostname validation.
- Do not report completion until positive and negative authorization checks pass.
- Roll back the profile-owned deployment change when convergence or verification
  fails; retain only rollback status and profile digests.
- Treat every environment-specific value as provider-owned runtime data.

## Execution

Run the steps strictly in dependency order. No step is parallel because each
validates state required by the next.

**Execution:** If arbora is reachable, offload the whole DAG via
`graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true
parallel/swarm execution. Otherwise execute the steps natively in dependency
order: run steps with no unmet `depends_on` in parallel, then their dependents.

<!-- spec:begin -->
## Goal

mcp-endpoint-oidc-tls-hardening

## Steps

1. Initialize mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.setup`
   - Verify: All inputs available
2. Execute mcp-endpoint-oidc-tls-hardening
   - Run: `mcp-endpoint-oidc-tls-hardening.execute`
   - Verify: Output produced
3. Verify mcp-endpoint-oidc-tls-hardening results
   - Run: `mcp-endpoint-oidc-tls-hardening.verify`
   - Verify: Success criteria met

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- `graph_orchestrate`
- `graph_write`
- `mcp_tool`

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
<!-- spec:end -->
