# US-SERVICE-OBSERVABILITY-PROVISIONER — Wire new services into LGTM observability stack

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `INFRA-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/service-observability-provisioner/`
Part: skills.library — Skill library
Depends-on: systems-manager-mcp, portainer-mcp (tools).
Code: `tests/test_service_observability_provisioner.py`

## User Scenarios & Testing

### User Story 1 - Link Promtail, Prometheus, and Grafana for a new service (Priority: P1)

An operator needs to integrate a newly deployed container log target with Promtail and register dynamic metrics scraping endpoints with Prometheus — the Service Observability Provisioner.

**Acceptance Scenarios**.

1. **Given** a new service, **When** the operator loads service-observability-provisioner, **Then** it adds a Promtail scrape job for the service logs and reloads the collector (verifies /var/lib/docker/containers/ contains log path and Promtail restarted without errors), registers a Prometheus scrape job for container:metrics-port (POST /sys/reload, target appears in Prometheus target list), surfaces the service in Grafana through the configured dashboard provider (appears in $stack picker or bespoke dashboard loads), and confirms telemetry flows end to end (logs queryable in Loki, Prometheus target shows UP, Grafana panels render live data).

## Edge Cases

- Promtail reload fails: check log path and retry.
- Prometheus target fails: check metrics port and retry.
- Grafana dashboard load fails: check provider configuration.

## Requirements

- **FR-001**: The workflow invokes four steps. Rows: `US-SERVICE-OBSERVABILITY-PROVISIONER-R001`, `US-SERVICE-OBSERVABILITY-PROVISIONER-R001.1` to `.4`.
- **FR-002**: The workflow enforces end-to-end telemetry confirmation. Rows: `US-SERVICE-OBSERVABILITY-PROVISIONER-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-SERVICE-OBSERVABILITY-PROVISIONER-R003`.

## Success Criteria

- **SC-001**: The workflow links Promtail, registers Prometheus, surfaces Grafana, and confirms telemetry. Rows: `US-SERVICE-OBSERVABILITY-PROVISIONER-R001.1` through `.4`.
- **SC-002**: Logs are queryable in Loki, Prometheus UP, Grafana renders data. Rows: `US-SERVICE-OBSERVABILITY-PROVISIONER-R002`.

## Assumptions

- systems-manager-mcp and portainer-mcp are accessible.
- LGTM stack (Loki, Grafana, Prometheus, Promtail) is running.

## Why a new spec

No spec owns the service-observability-provisioner skill that wires new services into the LGTM observability stack.

## Scope and interfaces

In scope: the service-observability-provisioner skill and its four steps.

Out of scope: the individual service containers, the LGTM stack components, and the MCP servers.
