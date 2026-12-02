---
name: host-disk-reclaimer
domain: system
skill_type: skill
description: >-
  Find what consumes disk on a host and safely reclaim space: read-only df/du discovery, then gated cleanup of caches, merged git worktrees, registry GC, docker prune, and duplicate venvs. Use when a filesystem is full or the user asks to free space. Do NOT use to delete application data, dump databases, or migrate live services.
license: MIT
tags: [system, disk, cleanup, docker, registry, git-worktree, cache, venv, ops]
metadata:
  spec_digest: '52f5a301b53c1d364d765786604984803b368c004bd1f61d1799518de04202f5'
  version: '1.7.0'
  author: Knuckles-Team
---

# Host Disk Reclaimer

Scope: Discover what is consuming disk on a host and safely reclaim space. Use when a filesystem is full or nearly full ("no space left on device", df shows 90%+), when /home or / is ballooning, or when the user asks to free up space, clean caches, prune stale git worktrees, garbage-collect a Docker registry, or consolidate per-repo virtualenvs. Runs read-only discovery (df + du breakdown) first, then gated reclamation in safety order: regenerable caches, merged+clean git worktrees, Docker registry GC, docker system prune, and redundant venv consolidation — always preserving in-flight work, live service data, and application databases. Works on the local host or, for a remote host, via tunnel-manager (SSH) and container-manager-mcp (Docker over SSH). Do NOT use to delete application data, dump databases, or migrate/rotate live services to other hosts (that is a deployment-planner + tunnel-manager job).

Free space on a host by **discovering** the biggest consumers, then **reclaiming**
only what is safe — never touching in-flight work, live service data, or databases.

All scripts live in `scripts/` and default to **dry-run / read-only**; destructive
steps require an explicit `--apply`. Make them executable once: `chmod +x scripts/*`.

## Golden rules
- **Discover before deleting.** Always run discovery first and let the sizes drive priorities.
- **Reclaim regenerable things only.** Caches, merged worktrees, orphaned registry blobs, duplicate venvs — all rebuildable. Never delete source, databases, or a service's bind-mounted data.
- **Preserve in-flight work.** A git worktree is removed only if it is BOTH clean AND merged. Dirty/unmerged = keep.
- **Measure each step.** Capture `df -h <fs>` before/after so reclaimed space is reported, not guessed.
- **`du` is slow** on big trees (minutes) — run discovery/measurement in the background; do not block on it.

## Step 1 — Discover (read-only)
Run `scripts/discover_disk.sh [TARGET_DIR]`. It reports: the fullest filesystem,
the top-level `du` breakdown of the target, the size of package caches, the git
worktree count/size, the number of `.venv` dirs, and the Docker registry container.
Identify which category dominates — that is where to focus.

Typical ranking on a dev/homelab host: **git worktrees > docker registry > workspace venvs > package caches**.

## Step 2 — Reclaim, safest first
Run each step's script in **dry-run** to preview, then re-run with `--apply`.
Record `df -h` before/after each.

1. **Package & tool caches** (safest) — `scripts/clear_caches.sh [REPO_ROOT]`.
   Clears `uv`/`pip`/`torch`/`pre-commit` caches and (if REPO_ROOT given) per-repo
   `__pycache__`/`.mypy_cache`/`.ruff_cache`/`.pytest_cache`/`.hypothesis`.
2. **Stale git worktrees** (usually the biggest win) —
   `scripts/prune_worktrees.py <worktrees-root>` (dry-run) → review the KEEP list →
   `--apply`. Removes only clean+merged worktrees via `git worktree remove` and
   deletes their merged branches; keeps everything dirty or unmerged.
3. **Docker registry GC** — `scripts/registry_gc.sh` (dry-run shows eligible blobs)
   → `--apply`. Reclaims orphaned blobs from overwritten/untagged image pushes.
   Needs `delete.enabled: true`; safest with no concurrent pushes.
4. **Docker system prune** — remove unused images/containers/volumes/build cache.
   On a SHARED swarm host be conservative: prefer `docker buildx prune -f` (build
   cache only) and `docker image prune -f` (dangling only) over a full
   `docker system prune --all --volumes`, which can evict images other nodes pull.
   Note: Docker's data-root is usually on `/`, not `/home` — confirm with
   `docker info` before assuming a prune helps the full filesystem.
5. **Consolidate virtualenvs** — `scripts/consolidate_venvs.sh <SHARED_VENV> <PACKAGES_ROOT>`
   (dry-run lists packages missing from the shared venv) → `--apply` installs those
   editable (`--no-deps`) then removes the redundant per-repo `.venv` dirs. Verify
   the shared venv imports every package (0 missing) before relying on it.

## Step 3 — Report & recommend
Summarize total reclaimed (sum of before/after `df` deltas) and the new headroom.
For heavy **live service data** seen in discovery (e.g. media, registry, DB volumes,
Prometheus TSDB) that cannot be deleted, do NOT move it here — recommend rotating
the service to a host with capacity using the `deployment-planner` skill (pick the
target by free capacity) and `tunnel-manager` (rsync the bind-mount + redeploy the
stack). Surface it as a proposal for the user to approve.

## Steps

1. Discover consumers read-only with `scripts/discover_disk.sh [TARGET_DIR]` and record `df -h <fs>`. Verify that the output names the fullest filesystem and the dominant category.
2. Reclaim regenerable caches with `scripts/clear_caches.sh [REPO_ROOT]` in dry-run first and `scripts/clear_caches.sh [REPO_ROOT] --apply` after review. Verify that `df -h <fs>` shows more free space than before.
3. Prune merged and clean worktrees with `scripts/prune_worktrees.py <worktrees-root>`, review the KEEP list, and rerun with `--apply`. Verify that `git worktree list` no longer shows removed entries and dirty ones remain.
4. Run `scripts/registry_gc.sh`, `docker buildx prune -f` and `scripts/consolidate_venvs.sh <SHARED_VENV> <PACKAGES_ROOT>` as needed, dry-run first. Verify that `df -h <fs>` improves and the shared venv reports 0 missing packages.
5. Report the total reclaimed from the `df` deltas. Verify that the report lists before and after sizes per step and any proposed host rotation.

## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| `df` is unchanged after `docker system prune` | Docker data-root is on `/` and not on the full `/home` partition | Check `docker info | grep "Docker Root Dir"` and target the filesystem that is actually full. |
| Worktree stays in the KEEP list | It is dirty or its branch is unmerged | Commit or merge the work, or leave it, since only clean and merged worktrees are removed. |
| Registry GC finds no blobs to delete | `delete.enabled` is not true | Set `delete.enabled: true` in the registry config (`/etc/distribution/config.yml` for registry:3), restart the registry and rerun `scripts/registry_gc.sh`. |
| Slow first commit after cache clear | The `pre-commit` cache was removed | Wait for hook environments to reinstall once, no action needed. |

## Remote hosts
This skill is host-agnostic. To reclaim space on a REMOTE machine:
- Discovery / cache / worktree / venv steps: run the scripts over SSH via
  `tunnel-manager` (the inventory alias resolves to `ssh://user@host:port`), or use
  `host-resource-sampler` for the df/utilization snapshot.
- Docker steps: use `container-manager-mcp` (`cm__container_operations` →
  `exec_in_container` / `prune_containers`, `cm__image_operations`,
  `cm__volume_operations`, `cm__system_operations` → `prune_system`) with
  `host=<alias>` to target that machine's Docker over SSH — no need to copy scripts.

## Known gotchas (from real runs)
- A separate `/home` partition can be 100% full while `/` has hundreds of GB free — always check **which** filesystem is constrained; a host `docker system prune` frees `/var/lib/docker` (usually on `/`), not `/home`.
- Clearing the `pre-commit` cache makes the next `pre-commit`/commit slow (it reinstalls hook envs) — expect a one-time delay.
- registry:3 config is `/etc/distribution/config.yml` (registry:2 used `/etc/docker/registry/config.yml`) — the GC script auto-detects.
- Deleting per-repo `.venv`s only affects local dev/test; running services use container venvs, not these.

<!-- spec:begin -->
## Goal

Discover disk usage and safely reclaim space

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
