---
name: host-resource-sampler
skill_type: skill
description: >
  System resource sampling atomic skill. Gathers CPU, memory, disk, and load
  average utilization metrics across multiple remote hosts via SSH.
domain: system
license: MIT
tags: [metrics, host, monitoring, system, telemetry]
metadata:
  spec_digest: 'eada1dfb2c0b2020e28acf5549f56465500df9524c9397ab7ea323837a425687'
  version: '1.7.0'
  author: Knuckles-Team
requires:
  - systems-manager-mcp
  - tunnel-manager-mcp
---

# Host Resource Sampler Skill

Stateless atomic operation to establish SSH connections or invoke system utility calls across inventory hosts, execute diagnostic metrics sweeps, parse utilization outputs (CPU core loads, memory allocation, storage disk capacities, process queue sizes), and output a standardized telemetry JSON structure indicating current server constraints.

## Prerequisites

- `systems-manager-mcp` — for retrieving OS statistics, executing diagnostic shell probes, and sampling process metrics.
- `tunnel-manager-mcp` — for executing commands concurrently across remote nodes.

## Steps

1. Run the sampling commands such as `cat /proc/loadavg`, `free -m` and `df -h` on each host via `tunnel-manager-mcp` `run_command`. Verify that `sampling_results` has non-empty output for every host alias.
2. Parse the raw output into CPU, load, memory and disk ratios. Verify that `host_metrics` has `cpu_pct`, `load_avg`, `mem_pct` and `disk_pct` for each host.
3. Compile the telemetry report and flag hosts over CPU 90%, memory 92% or disk 88%. Verify that `status` is SUCCESS and `summary_markdown` marks alerting hosts.

### Step 1: execute_resource_queries
Coordinate concurrent telemetry sweeps across target hosts using secure command pipelines:
- Construct diagnostic sampling commands:
  - CPU & Load Average: `top -bn1 | grep "Cpu(s)"` or `cat /proc/loadavg`
  - Memory: `free -m` or `vmstat 1 2`
  - Disk Space & I/O: `df -h` and `iostat -d 1 2` (if available)
- Invoke remote sweeps:
  - Dispatch commands concurrently using `tunnel-manager-mcp` (e.g. `run_command` across the target cluster group or single inventory alias).
  - Capture standard stdout metrics logs and stderr messages.
- Output parameters:
  - `sampling_results`: Key-value map of host aliases to their raw command output logs.

### Step 2: parse_utilization_metrics [depends_on: execute_resource_queries]
Extract numerical utilization ratios and parse raw streams using robust pattern matches:
- Parse CPU usage:
  - Extract idle percentage (`id`) and calculate active CPU load percentage (`100 - idle`).
  - Extract 1-minute, 5-minute, and 15-minute load averages.
- Parse Memory metrics:
  - Extract total, used, free, and buffered/cached memory sizes in megabytes.
  - Calculate memory usage percentage: `(used / total) * 100`.
- Parse Disk partition utilization:
  - Map active mount points (specifically root `/` and primary data volumes).
  - Extract percentage used and absolute gigabytes remaining.
- Output parameters:
  - `host_metrics`: Detailed mapping of host metrics including `{ cpu_pct: Float, load_avg: List, mem_pct: Float, disk_pct: Float }`.

### Step 3: compile_telemetry_report [depends_on: parse_utilization_metrics]
Synthesize the metrics scorecard and execute warning rules for system limits:
- Identify high-utilization alerts:
  - Mark hosts exceeding defined limits (e.g. CPU > 90%, Memory > 92%, Disk Space > 88%).
- Format output payloads:
  - Standardize JSON object of the sweep status.
  - Build a clean markdown utilization dashboard displaying host columns, system bars, and highlight symbols next to any alert-flagged nodes.
- Output parameters:
  - `status`: "SUCCESS" or "FAILED"
  - `payload`: Standardized JSON representation of the host utilization.
  - `summary_markdown`: Markdown visualization of the server metrics dashboard.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| Command times out on a host | SSH or tunnel not available | Check the host with `tunnel-manager-mcp` and rerun the sweep for the failed alias. |
| `top` output not parsed | Locale or format differs | Use `cat /proc/loadavg` and `free -m` as fallback sources. |
| Wrong disk reported | Primary volume not mapped | Map mount points from `df -h` and include the data volume. |

<!-- spec:begin -->
## Goal

Gather CPU, memory, disk, and load average across hosts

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
