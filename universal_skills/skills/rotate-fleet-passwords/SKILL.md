---
name: rotate-fleet-passwords
description: >-
  Set one unified OS-account password across many hosts over SSH, and optionally the iDRAC/BMC user, verifying each host and reporting a per-host summary. Use to rotate, unify, or change login passwords across a fleet or rotate BMC passwords. Do NOT use for SSH key distribution (ssh-bootstrap), app secrets (secret-vault-manager), or a single-host passwd.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: 'aae39b5153afb0b32d96390cbaa8247e3c915287d11df8b04f1ebbea8ed58fb7'
  version: '1.9.0'
  author: Knuckles-Team
  domain: infrastructure
  skill_type: skill
  tags: [infra, security, credentials, password, ssh, ipmi, idrac, fleet, rotation, openbao, vault, token]
---

# Rotate Credentials

Scope: Set one unified OS-account password across many hosts over SSH (and optionally the in-band iDRAC/BMC user), verifying each and reporting a per-host summary. Use when the user wants to rotate/unify/change login passwords across a fleet, set a shared recovery credential, onboard hosts to a common password, or rotate BMC passwords. Triggers: "rotate passwords", "unified password across hosts", "change my password everywhere", "set a shared console password", "rotate the OpenBao agent-apps-rw token". Do NOT use for SSH key distribution (use ssh-bootstrap), arbitrary app/secret-store secrets (use secret-vault-manager), or single-host one-off passwd.

Set a single **unified password** for an OS account (`--user`, required) across an entire
fleet over SSH, verify each host, and report OK/FAILED per host. Optionally rotate the
**in-band iDRAC/BMC** user-2 password in the same pass. Built to never abort on a bad
host — unreachable / sudo-prompting / crashing hosts are reported and skipped.

## When to use / not use
- **Use**: unify or rotate the login password across many hosts; set a shared recovery /
  console credential; rotate BMC user passwords; periodic credential rotation.
- **Skip**: SSH **key** setup (`ssh-bootstrap`); application/vault secrets
  (`secret-vault-manager`); a single host (`passwd` directly).

## Prerequisites
- `--ssh-user` (default: the current login user) has **passwordless sudo** + SSH-key access on every host.
- `--idrac` additionally needs `ipmitool` + `/dev/ipmi0` on the target (in-band, no creds).

## Bundled resources
- `scripts/rotate-credentials.sh` — the rotation tool (SSH + `chpasswd` + `passwd -S`
  verify, optional `ipmitool` BMC rotation). Idempotent, fail-soft.
- `references/usage.md` — invocations, safety model, host quirks, recovery. **Read it**
  before a fleet-wide rotation or when a host reports FAILED.

<!-- spec:begin -->
## Goal

Set one unified OS-account password across many hosts over SSH, and optionally the iDRAC/BMC user, verifying each host and reporting a per-host summary.

## Steps

1. Choose the hosts and the account, using `--hosts "ip1 ip2"` or `--inventory ~/.config/arbora/inventory.yaml` plus `--user <account>`.
   - Run: `--hosts "ip1 ip2"`
   - Verify: `ssh -o BatchMode=yes <host> sudo -n true` succeeds on a sample host, proving key access and passwordless sudo.
2. Preview with `scripts/rotate-credentials.sh --generate --inventory ~/.config/arbora/inventory.yaml --dry-run`.
   - Run: `scripts/rotate-credentials.sh --generate --inventory ~/.config/arbora/inventory.yaml --dry-run`
   - Verify: The printed host list matches the intended fleet and that nothing changed.
3. Rotate with `scripts/rotate-credentials.sh --generate --inventory ~/.config/arbora/inventory.yaml --user <account>` and add `--idrac` when the BMC user is in scope.
   - Run: `scripts/rotate-credentials.sh --generate --inventory ~/.config/arbora/inventory.yaml --user <account>`
   - Verify: The summary line reads `=== rotated N OK, M failed ===` with M equal to 0.
4. Protect the credential record. If `--out <file>` was used, verify with `git check-ignore <file>` that the file is gitignored.
   - Run: `--out <file>`
   - Verify: Verify with `git check-ignore <file>` that the file is gitignored.
5. Re-run only failed hosts with `scripts/rotate-credentials.sh --user <account> --password <same password> --hosts "<failed hosts>"`.
   - Run: `scripts/rotate-credentials.sh --user <account> --password <same password> --hosts "<failed hosts>"`
   - Verify: The second summary shows every host OK.
6. For the OpenBao `agent-apps-rw` token, follow the runbook below and verify with the `lookup-self` call that policies show `agent-apps-rw` and the canary read-back prints `ok`.
   - Run: `agent-apps-rw`
   - Verify: Verify with the `lookup-self` call that policies show `agent-apps-rw` and the canary read-back prints `ok`.

## Outputs

- Verify with the `lookup-self` call that policies show `agent-apps-rw` and the canary read-back prints `ok`.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: `ssh -o BatchMode=yes <host> sudo -n true` succeeds on a sample host, proving key access and passwordless sudo | Add a NOPASSWD sudoers entry for the SSH user on the host, then re-run for that host with the same `--password` |
| Step 2 fails | The check did not hold: The printed host list matches the intended fleet and that nothing changed | Add a NOPASSWD sudoers entry for the SSH user on the host, then re-run for that host with the same `--password` |
| Step 3 fails | The check did not hold: The summary line reads `=== rotated N OK, M failed ===` with M equal to 0 | Add a NOPASSWD sudoers entry for the SSH user on the host, then re-run for that host with the same `--password` |
| Step 4 fails | The check did not hold: Verify with `git check-ignore <file>` that the file is gitignored | Add a NOPASSWD sudoers entry for the SSH user on the host, then re-run for that host with the same `--password` |
| Step 5 fails | The check did not hold: The second summary shows every host OK | Add a NOPASSWD sudoers entry for the SSH user on the host, then re-run for that host with the same `--password` |
| Step 6 fails | The check did not hold: Verify with the `lookup-self` call that policies show `agent-apps-rw` and the canary read-back prints `ok` | Re-mint with `policies=["agent-apps-rw"]` and use the `apps` mount path `/v1/apps/data/...` |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Host reports FAILED with a sudo prompt | The `--ssh-user` lacks passwordless sudo on that host | Add a NOPASSWD sudoers entry for the SSH user on the host, then re-run for that host with the same `--password` |
| Host reports FAILED as unreachable | Network, SSH key or host-down problem | Fix key access (see `ssh-bootstrap`) or power the host up, then re-run for that host only |
| iDRAC rotation succeeds but BMC login fails with the full password | IPMI user passwords cap at 16 bytes | Re-run with a 16-character `--password` for hosts using `--idrac` |
| `passwd -S` does not show `P` after rotation | The password tools crashed on that host | Read `references/usage.md` quirks, fix the host and re-run, because SSH keys are unaffected and only console login is at risk |
| OpenBao canary write returns 403 | The token lacks `apps/data/*` or the wrong mount was used | Re-mint with `policies=["agent-apps-rw"]` and use the `apps` mount path `/v1/apps/data/...` |

## Procedure

### 1. Choose hosts + password
Hosts come from `--hosts "ip1 ip2 ..."` or `--inventory <ansible-inventory>` (parses
`ansible_host:` lines). Password from `--password PW` or `--generate` (strong 20-char alnum,
printed once).

### 2. Dry-run first
```bash
scripts/rotate-credentials.sh --generate --inventory ~/.config/arbora/inventory.yaml --dry-run
```
Confirm the host list and intended action — nothing is changed.

### 3. Rotate
```bash
scripts/rotate-credentials.sh --generate \
    --inventory ~/.config/arbora/inventory.yaml \
    --user <account> [--idrac] [--out ~/Workspace/inventory/.env]
```
Each host: `chpasswd` the account → verify `passwd -S` shows `P` → (if `--idrac`) set BMC
user-2 + `ipmitool user test`. Capture the printed password. With `--out`, the credential
record is appended to a file — **that file must be gitignored** (plaintext secret).

### 4. Review the summary
`=== rotated N OK, M failed ===` plus per-host lines. Investigate any FAILED host (common
causes: sudo prompts, unreachable, or password tools crashing — see `references/usage.md`),
fix it, and re-run targeting just that host with the same `--password`.

## Safety notes
- SSH **key** auth is independent of the OS password, so a rotation never locks you out of
  SSH — only of console login. Recovery = re-run with a known `--password`.
- iDRAC IPMI user passwords cap at 16 bytes; use a 16-char password if `--idrac` and you
  need the full BMC password to match.
- Never commit the creds file. Add `.env`/secrets to `.gitignore`.

## OpenBao agent-apps-rw token rotation (6-month runbook)

A separate credential from the OS passwords above, but the **same rotation discipline**:
a single secret that, if it expires, takes the whole MCP fleet down. The fleet OpenBao
(`$BAO_ADDR`, KV v2) stores per-service secrets at `apps/<service>`; every
`*-mcp` service is injected with a shared **`agent-apps-rw`** token (policy `agent-apps-rw`:
`crud apps/data/*`, `list apps/metadata/*`) so connectors can read/write their secrets.
Rotate this token on a fixed 6-month cadence.

### Why it expired, and why a periodic token is the fix
The original token had a **finite TTL** (a fixed max lifetime). Service tokens default to
expiring; nothing renewed it, so when the TTL elapsed the token was revoked automatically.
Every `openbao-mcp` read and every connector write then failed (403/permission-denied),
which is the recent outage. A **periodic token** removes the absolute max-TTL: it can be
renewed indefinitely as long as it is renewed at least once within each `period` window
(`768h` ≈ 32 days here). So the fleet token never hits a hard expiry — it only needs a
heartbeat renewal inside the period (see cadence below), and you re-mint cleanly every
6 months for hygiene.

### Mint a fresh periodic token (break-glass)
Use the **root token** as break-glass only — `BAO_ROOT_TOKEN` lives in
the OpenBao service env file. Mint a renewable periodic token scoped to the `agent-apps-rw`
policy:

```bash
# Break-glass: read the root token from the openbao service env (do NOT echo/commit it)
export BAO_ADDR=https://openbao.example.com
export BAO_ROOT_TOKEN="$(grep -E '^BAO_ROOT_TOKEN=' "$OPENBAO_ENV_FILE" | cut -d= -f2-)"

# Mint a periodic, renewable token bound to the agent-apps-rw policy
NEW_TOKEN="$(curl -sf -X POST \
  -H "X-Vault-Token: ${BAO_ROOT_TOKEN}" \
  -H 'Content-Type: application/json' \
  -d '{"policies":["agent-apps-rw"],"period":"768h","renewable":true,"display_name":"agent-apps-rw","no_default_policy":true}' \
  "${BAO_ADDR}/v1/auth/token/create" | python3 -c 'import sys,json;print(json.load(sys.stdin)["auth"]["client_token"])')"
```

`period=768h` makes it periodic (no max-TTL); `renewable=true` lets the heartbeat extend it;
`no_default_policy=true` keeps it least-privilege (only `agent-apps-rw`).

### Stash + distribute the new token
Persist a copy of the new token in OpenBao itself so the next operator can find it
without break-glass, then push it to every consumer and redeploy:

```bash
# 1. Stash the new token at apps/_meta-agent-apps-rw on the `apps` KV v2 mount.
#    The policy grants `apps/data/*` and `apps/metadata/*` — the mount is `apps`,
#    NOT the default `secret`, so the API path is /v1/apps/data/<path>.
curl -sf -X POST -H "X-Vault-Token: ${BAO_ROOT_TOKEN}" \
  -d "{\"data\":{\"token\":\"${NEW_TOKEN}\",\"period\":\"768h\",\"minted\":\"$(date -u +%FT%TZ)\"}}" \
  "${BAO_ADDR}/v1/apps/data/_meta-agent-apps-rw"
```

- **Distribute to `apps/*`:** the token IS the read/write credential for the `apps/<service>`
  tree — nothing per-secret to rewrite; the new token simply replaces the old one wherever
  it is injected.
- **Distribute to each `*-mcp` service env:** update the injected token value (the
  `OPENBAO_TOKEN` / `BAO_TOKEN` / `VAULT_TOKEN` env var, whichever each compose file uses)
  for every `*-mcp` service so connectors and `openbao-mcp` pick up the new token.
- **Redeploy:** restart/redeploy the affected services so the new env takes effect
  (`docker compose up -d` / swarm `service update --force` on the manager node). Confirm
  `openbao-mcp` comes back healthy first, then the connectors.

### Renewal cadence (the heartbeat that prevents another expiry)
A periodic token must be renewed at least once per `period` (768h ≈ 32 days). Pick one:

```bash
# Self-renew using the token itself (run well inside the 768h window, e.g. weekly)
curl -sf -X POST -H "X-Vault-Token: ${NEW_TOKEN}" "${BAO_ADDR}/v1/auth/token/renew-self"
```

- **Heartbeat:** schedule `renew-self` weekly (cron / scheduled rotation job) so the token
  is always far from its period boundary — a single missed renewal then has weeks of slack.
- **Full re-mint:** re-run the *Mint* + *Distribute* steps every **6 months** for hygiene
  (fresh secret material), even though the periodic token would survive on heartbeats alone.
- Set a calendar reminder for both: weekly renew check, 6-month re-mint.

### Verify read/write on `apps/*`
Prove the new token actually has `agent-apps-rw` before declaring the rotation done:

```bash
# Token is valid + periodic (period shown, no hard expiry surprise)
curl -sf -H "X-Vault-Token: ${NEW_TOKEN}" "${BAO_ADDR}/v1/auth/token/lookup-self" \
  | python3 -c 'import sys,json;d=json.load(sys.stdin)["data"];print("policies",d["policies"],"period",d.get("period"),"renewable",d["renewable"])'

# WRITE then READ a canary on the `apps` KV v2 mount (then delete it). Paths are
# apps/data/* (read/write) and apps/metadata/* (delete) — the mount granted by the
# `agent-apps-rw` policy, not the default `secret` mount.
curl -sf -X POST -H "X-Vault-Token: ${NEW_TOKEN}" \
  -d '{"data":{"canary":"ok"}}' "${BAO_ADDR}/v1/apps/data/_rotation-canary"
curl -sf -H "X-Vault-Token: ${NEW_TOKEN}" "${BAO_ADDR}/v1/apps/data/_rotation-canary" \
  | python3 -c 'import sys,json;print("read-back:",json.load(sys.stdin)["data"]["data"]["canary"])'
curl -sf -X DELETE -H "X-Vault-Token: ${NEW_TOKEN}" "${BAO_ADDR}/v1/apps/metadata/_rotation-canary"
```

Expect `policies ['agent-apps-rw']`, a non-empty `period`, `renewable True`, and
`read-back: ok`. Finally, hit one live `*-mcp` service (e.g. `openbao-mcp`) end-to-end to
confirm connectors read their real secrets. **Revoke the OLD token** once all services
are confirmed on the new one — revoke it **by its accessor** (you don't need the old
token's plaintext) via the root token:

```bash
# Revoke the OLD token by accessor. Find the accessor with `auth/token/lookup`
# (accessors are also listed under `auth/token/accessors`), then revoke it.
curl -sf -X POST -H "X-Vault-Token: ${BAO_ROOT_TOKEN}" \
  -d "{\"accessor\":\"${OLD_TOKEN_ACCESSOR}\"}" \
  "${BAO_ADDR}/v1/auth/token/revoke-accessor"
```

### Operator checklist
- [ ] Read `BAO_ROOT_TOKEN` from the OpenBao service env file (`$OPENBAO_ENV_FILE`) (break-glass; never echo/commit).
- [ ] Mint periodic token: `POST /v1/auth/token/create` `policies=[agent-apps-rw] period=768h renewable=true`.
- [ ] Stash new token at `apps/_meta-agent-apps-rw` (KV v2).
- [ ] Replace the injected token in **every `*-mcp` service env**.
- [ ] Redeploy affected services; confirm `openbao-mcp` healthy, then connectors.
- [ ] Schedule weekly `renew-self` heartbeat (within the 768h period).
- [ ] Verify: `lookup-self` shows `agent-apps-rw`/period/renewable, and the `apps/*` canary write+read+delete passes.
- [ ] Revoke the OLD token **by accessor** (`POST /v1/auth/token/revoke-accessor`).
- [ ] Set the 6-month re-mint calendar reminder.
