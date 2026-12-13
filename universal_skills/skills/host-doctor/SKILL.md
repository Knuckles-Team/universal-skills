---
name: host-doctor
description: >-
  Onboard-diagnose a host (or a whole fleet) and remediate under gate. Use when a machine is hot, sluggish, throwing a drive fault, or newly onboarded and you want a single "how is this host doing, and make it run cool" pass. Diagnosis is read-only; every change is gated on user approval.
metadata:
  version: '1.9.0'
  spec_digest: '5245e916ef9176055fe84c2053feaa5685e43a5ef2a9d693eecc36000788acee'
  version: '1.9.0'
  skill_type: workflow
  domain: infrastructure-workflows
  agent: infrastructure_operator
  team_config:
    name: infrastructure_ops_team
    task_pattern: host onboarding diagnostics and gated remediation
    execution_mode: parallel
    specialist_ids:
      - discovery-agent
      - inspector-agent
      - remediation-agent
    tool_assignments:
      discovery-agent: [tun_tm_system, tun_tm_hosts]
      inspector-agent: [tun_tm_remote, sm_process_operations, sm_storage_health, fan_manager_ipmi_sel, fan_manager_ipmi_sensors]
      remediation-agent: [sm_process_operations, sm_system_operations]
  tags: [infra, host, diagnostics, onboarding, process, zombie, swap, storage, smart, bmc, ipmi, drive-fault, remediation]
  concept: CONCEPT:INFRA-001
---

# Host Doctor Workflow

Scope: Onboard-diagnose a host (or a whole fleet) and remediate under gate. Validates the OS/kernel/arch, samples CPU/mem/disk/load utilization, inspects processes for zombies, runaway/orphaned hogs, and swap exhaustion, and checks PHYSICAL storage + BMC health (SMART incl. RAID megaraid passthrough, drive-slot/IPMI faults, predicted failures) that the filesystem checks miss — then, only after presenting the findings and getting explicit per-host confirmation, remediates by delegating to the systems-issue-troubleshooter workflow (kill rogue PIDs, reclaim swap/temp), and re-verifies. Use when a machine is hot, sluggish, throwing a drive fault, or newly onboarded and you want a single "how is this host doing, and make it run cool" pass. Composes hardware-profile-sweep, host-resource-sampler, and host-process-inspector over tunnel-manager SSH, plus sm_storage_health (systems-manager) and the fan-manager IPMI/BMC tools. Diagnosis is read-only; every change is gated on user approval.

**CONCEPT:INFRA-001**

Onboard-diagnose a host (or fleet) — OS validation + resource utilization + process /
zombie / runaway / swap inspection + physical-storage/BMC health — and remediate **only
under explicit per-host approval**. The four diagnostic steps are read-only and run in
parallel; remediation delegates to `systems-issue-troubleshooter` and is gated behind a
user decision (drive faults are surfaced as hardware replace candidates, never
auto-remediated).

<!-- spec:begin -->
## Goal

Onboard-diagnose a host (or a whole fleet) and remediate under gate.

## Steps

1. Profile hardware by running the `hardware-profile-sweep` skill on each target.
   - Run: `hardware-profile-sweep`
   - Verify: OS, core count and accelerator data are returned for each host.
2. Sample utilization by running the `host-resource-sampler` skill.
   - Run: `host-resource-sampler`
   - Verify: CPU, load, memory and disk values are listed and over-threshold nodes are flagged.
3. Inspect processes by running the `host-process-inspector` skill with `sm_process_operations`.
   - Run: `host-process-inspector`
   - Verify: The output lists runaways, zombies, swap holders and a prioritized candidate list.
4. Check physical disks with `sm_storage_health` using action `report`.
   - Run: `sm_storage_health`
   - Verify: Every drive reports SMART status and that BMC drive faults are listed as replace candidates.
5. Present the dashboard through `tun_tm_remote` and ask which candidates to act on for each host.
   - Run: `tun_tm_remote`
   - Verify: A per-host approval is recorded before any change.
6. Remediate approved items through the `systems-issue-troubleshooter` workflow.
   - Run: `systems-issue-troubleshooter`
   - Verify: Each PID cmdline was re-read before `kill_process` and that only approved actions ran.
7. Re-run `host-resource-sampler` and persist the run with `graph_write`.
   - Run: `host-resource-sampler`
   - Verify: Load or swap has recovered and that `graph_query` returns the stored run.

## Outputs

- Load or swap has recovered and that `graph_query` returns the stored run.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: OS, core count and accelerator data are returned for each host | Compare load with the core count from the sweep before flagging the host. |
| Step 2 fails | The check did not hold: CPU, load, memory and disk values are listed and over-threshold nodes are flagged | Stop, read the output of `host-resource-sampler`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The output lists runaways, zombies, swap holders and a prioritized candidate list | Stop, read the output of `host-process-inspector`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: Every drive reports SMART status and that BMC drive faults are listed as replace candidates | Report as a reseat or replace candidate and do not auto-remediate. |
| Step 5 fails | The check did not hold: A per-host approval is recorded before any change | Stop, read the output of `tun_tm_remote`, fix the input it names and run the step again. |
| Step 6 fails | The check did not hold: Each PID cmdline was re-read before `kill_process` and that only approved actions ran | Stop, read the output of `systems-issue-troubleshooter`, fix the input it names and run the step again. |
| Step 7 fails | The check did not hold: Load or swap has recovered and that `graph_query` returns the stored run | Stop, read the output of `host-resource-sampler`, fix the input it names and run the step again. |
<!-- spec:end -->

### Step 0: hardware_profile_sweep
**Agent**: `discovery-agent`
**Tools**: `tun_tm_system, tun_tm_hosts`

Run the `hardware-profile-sweep` atomic skill to validate each target's OS/kernel/arch,
CPU, RAM, disks, and any GPU/accelerator. Establishes the baseline the load numbers are
judged against (load must be read relative to core count).
Expected: `os, cores, accelerator`

### Step 1: host_resource_sampler
**Agent**: `discovery-agent`
**Tools**: `tun_tm_system, tun_tm_hosts`

Run the `host-resource-sampler` atomic skill to sample CPU%, load average, memory %, and
disk % across the target host(s), flagging any node over the utilization thresholds.
Expected: `cpu, load, memory, disk`

### Step 2: host_process_inspector
**Agent**: `inspector-agent`
**Tools**: `tun_tm_remote, sm_process_operations`

Run the `host-process-inspector` atomic skill to rank CPU/RAM offenders by **full
cmdline**, flag orphaned-to-PID1 runaways, list zombie→parent pairs, detect swap
exhaustion + top swap holders and D-state blockers, and attribute culprit PIDs to their
tmux session where possible. Produces the prioritized **kill/reap/tune candidate** list.
Expected: `runaways, zombies, swap, candidates`

### Step 3: storage_bmc_health
**Agent**: `inspector-agent`
**Tools**: `sm_storage_health, fan_manager_ipmi_sel_*, fan_manager_ipmi_sensors_*`

Run `sm_storage_health` (action `report`) to check **physical** disk health that the
filesystem/process steps miss: SMART for every drive incl. RAID `megaraid` passthrough,
in-band PERC/LSI PD state, and BMC/IPMI **drive-slot faults** — correlated, so a
BMC-flagged disk with clean SMART media is classified as a **link/aging fault**
(reseat/replace), not media wear. For a remote host pass `host=<inventory-key>`; for
out-of-band BMC pass `params_json={"oob":true}` (the iDRAC credential is read from
OpenBao `apps/idrac` at runtime). For deeper BMC detail use the fan-manager IPMI tools
(`fan_manager_ipmi_sel_*` for the System Event Log history, `fan_manager_ipmi_sensors_*` action `type`
sensor_type `Drive Slot`). Flags failed/predicted-fail/faulted drives as **replace
candidates** (hardware action — never auto-remediated).
Expected: `disks, bmc_drive_faults, faults`

### Step 4: present_and_gate [depends_on: 0, 1, 2, 3]
**Agent**: `inspector-agent`
**Tools**: `tun_tm_remote`

Present the consolidated dashboard (OS validation + utilization + the ranked hog/zombie/
swap findings + drive/BMC faults + load-vs-cores verdict). Ask the user which candidates
to act on. Drive faults are surfaced as **hardware replace candidates** (physical action,
not auto-remediated). **No
change proceeds without an explicit, per-host choice.** Safest-first ordering: orphaned
runaways → reclaim swap → reap zombies (via parents) → wind down stale sessions.

### Step 5: remediate [depends_on: 4]
**Agent**: `remediation-agent`
**Tools**: `sm_process_operations, sm_system_operations`

Execute only the approved actions by delegating to the **`systems-issue-troubleshooter`**
workflow (`kill_process` for confirmed rogue/orphan PIDs, `clean_temp_files` /
`clean_package_cache`, swap reset). Verify each PID's identity (re-read cmdline) before
killing — PIDs recycle. Never kill a process still owned by a live interactive session
without naming the session and getting per-session confirmation.

### Step 6: verify_and_persist [depends_on: 5]
**Agent**: `discovery-agent`
**Tools**: `tun_tm_system, graph_write`

Re-run `host-resource-sampler` to confirm the load/swap recovered (load decays over
~1–15 min — re-sample, don't expect an instant drop). Persist the run (findings, actions
taken, before/after metrics) to the Knowledge Graph via `graph_write`.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Load looks high but cores are many | Load not read relative to core count | Compare load with the core count from the sweep before flagging the host. |
| Kill target PID changed | PID recycled since inspection | Re-read the process cmdline and abort the kill if it does not match. |
| Drive flagged by BMC but SMART is clean | Link or aging fault | Report as a reseat or replace candidate and do not auto-remediate. |
| Load still high after remediation | Load average decays slowly | Re-sample after 1 to 15 minutes before judging. |

## Output
- Host Doctor results persisted in KG (`:HardwareNode` health + remediation audit)
- Structured report (MD/PDF): OS validation, utilization, ranked hogs/zombies/swap, actions
- Audit trail with timestamps, the PIDs acted on, and per-host approvals

## Execution

Run this workflow as a dependency-ordered DAG. Steps with no unmet `depends_on` run in
parallel; dependents run after their prerequisites complete.

- **Run first (in parallel):** Step 0 — hardware_profile_sweep; Step 1 — host_resource_sampler; Step 2 — host_process_inspector; Step 3 — storage_bmc_health
- **After level 0:** Step 4 — present_and_gate (user decision)
- **After Step 4:** Step 5 — remediate (only approved actions, via systems-issue-troubleshooter)
- **After Step 5:** Step 6 — verify_and_persist

**Execution:** If arbora is reachable, offload the whole DAG via `graph_orchestrate action=execute_workflow` (or the `kg-delegate` skill) for true parallel/swarm execution. Otherwise execute the steps natively in dependency order: run steps with no unmet `depends_on` in parallel, then their dependents.
