---
name: service-observability-provisioner
description: >
  Service Observability Provisioner atomic skill. Integrates new container log targets
  with Promtail and registers dynamic metrics scraping endpoints with Prometheus.
metadata:
  version: '1.9.0'
  spec_digest: '931030d36eca4e863f2c1331c5323b97f8190876feff3853b8ea9e53204c54b2'
  version: '1.9.0'
  skill_type: skill
  domain: infrastructure
  tags:
    - observability
    - prometheus
    - grafana
    - promtail
    - logging
    - monitoring
  requires:
    - systems-manager-mcp
    - portainer-mcp
---

# Service Observability Provisioner Skill

Stateless atomic operation to register and wire newly deployed services into the primary LGTM (Loki, Grafana, Temp, Prometheus) observability stack.

## Prerequisites

- `systems-manager-mcp` — for direct reading and editing of target collector configs (e.g. Promtail, Prometheus scrape targets).
- `portainer-mcp` — for validating container configurations, environment labels, and network ports.

<!-- spec:begin -->
## Goal

Service Observability Provisioner atomic skill.

## Steps

1. Add a Promtail scrape job for the service logs and reload the collector.
   - Run: `/var/lib/docker/containers/`
   - Verify: Verify that `/var/lib/docker/containers/` contains the service's log path and that Promtail restarted without errors.
2. Register a Prometheus scrape job for `<container-name>:<internal-metrics-port>` and hot-reload with POST `/sys/reload`.
   - Run: `<container-name>:<internal-metrics-port>`
   - Verify: Verify that the target appears in the Prometheus target list.
3. Surface the service in Grafana through the configured dashboard provider.
   - Run: `$stack`
   - Verify: Verify that the service appears in the `$stack` picker of MCP Per-Service or that its bespoke dashboard loads.
4. Confirm telemetry flows end to end.
   - Run: `UP`
   - Verify: Verify that logs are queryable in Loki, the Prometheus target shows `UP` and Grafana panels render live data.

## Outputs

- Verify that logs are queryable in Loki, the Prometheus target shows `UP` and Grafana panels render live data.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: Verify that `/var/lib/docker/containers/` contains the service's log path and that Promtail restarted without errors | Correct the `__path__` in the scrape block and restart the Promtail container. |
| Step 2 fails | The check did not hold: Verify that the target appears in the Prometheus target list | Fix `<internal-metrics-port>` in the scrape job and confirm the container shares the Prometheus network. |
| Step 3 fails | The check did not hold: Verify that the service appears in the `$stack` picker of MCP Per-Service or that its bespoke dashboard loads | Add it to the `mcp-fleet` scrape job and reload Prometheus. |
| Step 4 fails | The check did not hold: Verify that logs are queryable in Loki, the Prometheus target shows `UP` and Grafana panels render live data | Fix `<internal-metrics-port>` in the scrape job and confirm the container shares the Prometheus network. |
<!-- spec:end -->

### Step 1: Link Promtail Logging Path
Configure log capture for the target application:
- Verify container-label structure or direct host mapping for container logs (typically `/var/lib/docker/containers/<id>/*.log`).
- Add the log config block to Promtail's scrape configuration:
  ```yaml
  - job_name: <service-name>-logs
    static_configs:
      - targets: [localhost]
        labels:
          job: <service-name>
          __path__: /var/lib/docker/containers/*/<id>*.log
  ```
- Trigger reload or restart of the Promtail collector container.

### Step 2: Register Prometheus Metrics Scraper
Set up metrics discovery:
- Resolve the Prometheus collector profile and configuration sink through
  AgentConfig, then add a static or dynamic scraper job through that provider:
  ```yaml
  - job_name: '<service-name>'
    static_configs:
      - targets: ['<container-name>:<internal-metrics-port>']
  ```
- Hot-reload the Prometheus configuration via REST endpoint POST `/sys/reload` or container restart.

### Step 2b: Register Service Dashboard
Surface the new service's metrics in Grafana (datasources + a dashboard provider are already
provisioned through the AgentConfig dashboard-source reference; resolve the
Prometheus datasource identifier from that profile):
- **MCP / fleet services** need **no new dashboard** — the templated **MCP Per-Service**
  dashboard (`$stack` variable, `label_values(up{job="mcp-fleet"}, stack)`) and the
  **MCP Fleet Overview** pick it up automatically once it scrapes. Just confirm the new
  service appears in the `$stack` picker and the **Container Resources** dashboard (it groups
  by `container_label_com_docker_swarm_service_name`, kept by the cAdvisor label whitelist).
- **Platform services** with their own `/metrics`: add a panel set through the
  configured dashboard generator and source reference. Do not assume a repository
  path or hand-edit provider-managed generated JSON. Reference panels as:
  ```json
  { "datasource": { "type": "prometheus", "uid": "<datasource-uid>" },
    "targets": [ { "expr": "<your_service_metric>" } ] }
  ```
- Verify the configured dashboard provider loads the generated artifact within its
  referenced refresh policy.

### Step 3: Verify Telemetry Flows
Confirm log shipping and metric collection:
- Verify logs are queryable in Grafana Loki.
- Confirm metrics show as `UP` in Prometheus target status.
- Confirm the service's panels render in Grafana (its `$stack` row in MCP Per-Service, or its
  bespoke dashboard) with live data.

## Failure recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Promtail ships no logs | The `__path__` glob does not match the container id | Correct the `__path__` in the scrape block and restart the Promtail container. |
| Prometheus target is `DOWN` | Wrong metrics port or the container is not on the network | Fix `<internal-metrics-port>` in the scrape job and confirm the container shares the Prometheus network. |
| Service missing from the `$stack` picker | The service is not scraped under the `mcp-fleet` job | Add it to the `mcp-fleet` scrape job and reload Prometheus. |
