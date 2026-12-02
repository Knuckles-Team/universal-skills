---
name: ssl-expiry-checker
skill_type: skill
description: >
  Network SSL/TLS expiry checker atomic skill. Connects to targets, parses TLS certs,
  and returns expiration days and security grades.
domain: system
license: MIT
tags: [security, network, ssl, monitoring, tls]
metadata:
  spec_digest: 'b2ba4fc4cd7b0c0f9667f027fb72f13ee27b2d19ed237c93e8774c9d98efc6b2'
  version: '1.7.0'
  author: Knuckles-Team
requires:
  - systems-manager-mcp
---

# SSL Expiry Checker Skill

Stateless atomic operation to query target domain endpoints, establish TLS handshakes, extract active SSL/TLS peer certificate parameters, and evaluate expiration dates and security compliance grades.

## Prerequisites

- `systems-manager-mcp` — or system tools with socket network egress capability to perform TCP dial and TLS certificate inspection.

## Steps

1. Parse the `domains`, `port` and `timeout_seconds` inputs and resolve each name with `dig +short <domain>`. Verify that every domain either resolves or is logged as a DNS error.
2. Fetch each certificate with `openssl s_client -connect <domain>:<port> -servername <domain>`. Verify that the output contains a `notAfter` date for each reachable target.
3. Compute `days_remaining` and assign EXPIRED, CRITICAL, WARNING or OK as defined above. Verify that the JSON report holds `domain`, `status`, `days_remaining` and `valid_to` for every target.

### Step 1: resolve_target_endpoints
Parse and prepare the target network addresses for connection:
- Parse the input parameters which must contain:
  - `domains`: Runtime-resolved domain references to check (for example, a public
    test endpoint and an AgentConfig-managed private service)
  - `port`: Optional integer target port (default: 443)
  - `timeout_seconds`: Optional integer connection timeout (default: 5)
- Perform DNS lookup / resolution check for each target domain to verify it is reachable and active.
- Skip hostnames that do not resolve, recording DNS errors in the diagnostics.

### Step 2: fetch_tls_handshake [depends_on: resolve_target_endpoints]
Establish socket connections and extract active TLS certificates from the targets:
- For each resolved domain, execute a secure TCP connection to the specified port.
- Initiate a standard TLS client handshake, capturing the peer SSL certificate chain.
- Read and decode the certificate structure to extract core attributes:
  - Subject Common Name (CN) and Subject Alternative Names (SANs)
  - Issuer Name (e.g. Let's Encrypt, custom CA)
  - Serial Number and Signature Algorithm (e.g. SHA256-RSA)
  - `notBefore` (Valid From) date and `notAfter` (Valid To) date.
- Gracefully handle connection timeouts, refused connections, or SSL handshake failures (e.g. untrusted CA warnings or self-signed cert blocks).

### Step 3: evaluate_ssl_status [depends_on: fetch_tls_handshake]
Analyze certificate validity windows and assess alert levels based on remaining lifetimes:
- Calculate the precise number of days remaining until the certificate expires (`notAfter` timestamp minus current UTC time).
- Assign an operational security grade based on the expiration timeline:
  - **EXPIRED**: Expiration date has already passed. Action required immediately.
  - **CRITICAL**: Expiration is within 7 days. Critical renew warning.
  - **WARNING**: Expiration is within 14 days. Routine renew warning.
  - **OK**: Certificate is valid for 15+ days.
- Compile and return a structured JSON evaluation report:
  - `domain`: String (target name)
  - `status`: String ("OK", "WARNING", "CRITICAL", "EXPIRED", "ERROR")
  - `days_remaining`: Int (days until expiration)
  - `issuer`: String (CA issuer details)
  - `valid_to`: String (ISO-8601 validity end date)
  - `signature_algorithm`: String (e.g. sha256WithRSAEncryption)
  - `error_message`: String (null or connection/TLS handshake failure details)
- Print an actionable warning if any domain falls under WARNING, CRITICAL, or EXPIRED.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| DNS lookup returns nothing | Name is wrong or private resolver is unreachable | Fix the name or query the correct resolver with `dig @<resolver> <domain>`, and record the error in diagnostics. |
| Connection times out | Firewall blocks the port or timeout is too low | Raise `timeout_seconds` or test the port with `nc -vz <domain> <port>`. |
| Handshake fails with verify error | Self-signed or untrusted CA | Mark the target ERROR with the message in `error_message`, and add the CA to the trust store to get a grade. |

<!-- spec:begin -->
## Goal

Check SSL/TLS certificate expiration and security grades

## Steps

1. Initialize skill-graph-builder
   - Run: `skill-graph-builder.setup`
   - Verify: All inputs available
2. Execute skill-graph-builder
   - Run: `skill-graph-builder.execute`
   - Verify: Output produced
3. Verify skill-graph-builder results
   - Run: `skill-graph-builder.verify`
   - Verify: Success criteria met
4. Complete step 1 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 1 completes successfully
5. Complete step 2 of skill-workflow-builder
   - Run: `mcp_tool`
   - Verify: Step 2 completes successfully

## Outputs

- 001
- 002
- 003

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: All inputs available | Stop and report missing input |
| Step 2 fails | The check did not hold: Output produced | Read error output, fix issue, and continue |
| Step 3 fails | The check did not hold: Success criteria met | Read verification output and fix checks |
| Step 4 fails | The check did not hold: Step 1 completes successfully | - DAG has cycle: fix dependencies and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - DAG has cycle: fix dependencies and retry. |
<!-- spec:end -->
