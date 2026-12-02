---
name: network-topology-sweep
skill_type: skill
description: >
  Network Topology Sweep atomic skill. Discovers active subnets, VLANs,
  network interfaces, and connectivity states across all registered hardware nodes
  using tunnel-manager-mcp.
domain: infrastructure
tags:
  - networking
  - discovery
  - topology
  - scan
requires:
  - tunnel-manager-mcp
  - systems-manager-mcp
metadata:
  spec_digest: 'a290052fff3c9d96cb0db673d2de9686be1188bc4578f65d1fb9136cd84448aa'
  version: '1.7.0'
---

# Network Topology Sweep Skill

Stateless atomic operation to discover network segments, interfaces, routing tables, and connectivity states across physical and virtual hardware nodes.

## Prerequisites

- `tunnel-manager-mcp` — for remote host command execution and SSH inventory access.
- `systems-manager-mcp` — for system-level network diagnostics on the local node.

## Steps

1. Read the host inventory with `tunnel-manager-mcp` from `inventory.yaml`. Verify that the host list is non-empty.
2. Probe reachability with BatchMode SSH, for example `ssh -o BatchMode=yes <host> true`. Verify that each host is marked reachable or unreachable.
3. Scan interfaces with `ip addr show` and `ip route` on each reachable host. Verify that each host has at least one interface with an address.
4. Export the topology as JSON with `NetworkSubnet`, `NetworkInterface` and `VPNTunnel` entries. Verify that `python3 -m json.tool` parses the file.

### Step 1: Query Host Inventory
Retrieve the full list of target hosts and IP addresses from the inventory.yaml configuration using `tunnel-manager-mcp`.

### Step 2: Probe Host Connectivity
Execute BatchMode SSH connections to every node concurrently to determine active reachability.

### Step 3: Scan Network Interfaces
Run interface and routing scanning commands (`ip addr show`, `ip route`, `ifconfig`) on each reachable host to extract:
- Active network interfaces (NICs)
- IP addresses, subnets, and CIDR blocks
- VLAN configurations and bridges
- VPN interfaces (e.g., WireGuard, Tailscale)

### Step 4: Export Discovered Topology Data
Compile and format the parsed network profile into structured JSON for Arbora/topology mapping:
- `NetworkSubnet` properties (CIDR, boundary IPs)
- `NetworkInterface` properties (macAddress, mtu, speed, ipAddress)
- `VPNTunnel` configurations


## Failure recovery

| Failure | Cause | Recovery |
|---|---|---|
| Host unreachable | SSH key or network issue | Check the key in `inventory.yaml` and test with `ssh -v` |
| ifconfig not found | Not installed | Use `ip addr show` instead |
| JSON invalid | Unescaped output | Re-parse with `python3 -m json.tool` and fix the offending host |

<!-- spec:begin -->
## Goal

Discover subnets, VLANs, interfaces, connectivity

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
4. Complete step 1 of mcp-installer
   - Run: `mcp_config`
   - Verify: Step 1 completes successfully
5. Complete step 2 of mcp-installer
   - Run: `mcp_config`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - JSON merge fails: validate JSON and retry. Fix the underlying issue and retry. |
<!-- spec:end -->
