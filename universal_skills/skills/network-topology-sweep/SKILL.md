---
name: network-topology-sweep
description: >
  Network Topology Sweep atomic skill. Discovers active subnets, VLANs,
  network interfaces, and connectivity states across all registered hardware nodes
  using tunnel-manager-mcp.
metadata:
  version: '1.9.0'
  spec_digest: '60c2b4826c611f6fb30f1a82982754b38eccff636238528f62d9225c29a281fc'
  version: '1.9.0'
  skill_type: skill
  domain: infrastructure
  tags:
    - networking
    - discovery
    - topology
    - scan
  requires:
    - tunnel-manager-mcp
    - systems-manager-mcp
---

# Network Topology Sweep Skill

Stateless atomic operation to discover network segments, interfaces, routing tables, and connectivity states across physical and virtual hardware nodes.

## Prerequisites

- `tunnel-manager-mcp` — for remote host command execution and SSH inventory access.
- `systems-manager-mcp` — for system-level network diagnostics on the local node.

<!-- spec:begin -->
## Goal

Network Topology Sweep atomic skill.

## Steps

1. Read the host inventory with `tunnel-manager-mcp` from `inventory.yaml`.
   - Run: `tunnel-manager-mcp`
   - Verify: The host list is non-empty.
2. Probe reachability with BatchMode SSH, for example `ssh -o BatchMode=yes <host> true`.
   - Run: `ssh -o BatchMode=yes <host> true`
   - Verify: Each host is marked reachable or unreachable.
3. Scan interfaces with `ip addr show` and `ip route` on each reachable host.
   - Run: `ip addr show`
   - Verify: Each host has at least one interface with an address.
4. Export the topology as JSON with `NetworkSubnet`, `NetworkInterface` and `VPNTunnel` entries.
   - Run: `NetworkSubnet`
   - Verify: `python3 -m json.tool` parses the file.

## Outputs

- `python3 -m json.tool` parses the file.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The host list is non-empty | Stop, read the output of `tunnel-manager-mcp`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: Each host is marked reachable or unreachable | Check the key in `inventory.yaml` and test with `ssh -v` |
| Step 3 fails | The check did not hold: Each host has at least one interface with an address | Stop, read the output of `ip addr show`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: `python3 -m json.tool` parses the file | Stop, read the output of `NetworkSubnet`, fix the input it names and run the step again. |
<!-- spec:end -->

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
