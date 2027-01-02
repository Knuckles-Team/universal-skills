# US-FEATURE-STORE-BUILDER — Curated, documented feature dataset assembly

Part: skills — Universal Skills

Owner: universal-skills. Cross-repo IDs: `MERISTEM-HARNESS-CYCLE-R093`, `MERISTEM-ORCH-R001`.

## Delivery mapping

Component: `universal_skills/skills/feature-store-builder/`
Depends-on: quant-data-ingest, data-quality-auditor, data-dictionary-builder, dataset-profiler (atomic skills).
Code: `tests/test_feature_store_builder.py`

## User Scenarios & Testing

### User Story 1 - Build a documented feature store from raw market data (Priority: P1)

A researcher needs a reusable, documented feature store built from raw market data. The workflow ingests market data, validates it, documents it as a data dictionary, and profiles it.

**Acceptance Scenarios**:.

1. **Given** an asset universe, date range, and desired feature fields, **When** the quant-workflow-orchestrator loads feature-store-builder, **Then** it calls quant-data-ingest, data-quality-auditor, data-dictionary-builder, and dataset-profiler in sequential order, and returns normalized_market_dataset, quality_report, feature_data_dictionary, and feature_profile.

2. **Given** the workflow output, **When** the test reads the output section, **Then** it finds all four output fields and the prohibition "does not train or select a model."

### User Story 2 - Enforce no model training (Priority: P1)

This workflow only prepares documented data. It does not train or select a model.

The researcher needs documented data only, so model choice stays a separate decision.

**Acceptance Scenarios**:.

1. **Given** a request to train a model, **When** the workflow encounters this, **Then** it declines the extra scope.
2. **Given** any input configuration, **When** the workflow runs, **Then** the output contains only normalized_market_dataset, quality_report, feature_data_dictionary, and feature_profile.

### User Story 3 - Recover from data pipeline failures (Priority: P2)

The workflow declares three failure recovery cases with concrete actions.

The person who runs it needs each named failure to end in a concrete action, so a run does not stall.

**Acceptance Scenarios**:.

1. **Given** quant-data-ingest misses instruments, **When** the workflow detects this, **Then** it corrects the ticker list and re-runs Step 0.
2. **Given** quality audit fails rules, **When** the workflow detects this, **Then** it fixes the ingested data and reruns the audit.
3. **Given** a scope creep request (train model), **When** the workflow encounters this, **Then** it declines the extra scope.

### User Story 4 - Run as a sequential DAG with arbora offload (Priority: P2)

The workflow declares execution_mode: sequential and specialist_ids.

The person who runs it needs a declared step order with or without arbora, so results do not depend on where it runs.

**Acceptance Scenarios**:.

1. **Given** arbora reachable, **When** the workflow runs, **Then** it offloads to `graph_orchestrate action=execute_workflow`.
2. **Given** arbora not reachable, **When** the workflow runs natively, **Then** Steps run in strict sequential order.

## Edge Cases

- quant-data-ingest misses instruments: the recovery corrects the ticker list and re-runs Step 0.
- Quality audit fails rules: the recovery fixes the ingested data and reruns the audit.
- A scope creep request (train model): the recovery declines the extra scope.

## Requirements

- **FR-001**: The workflow invokes four specialist skills in order. Rows: `US-FEATURE-STORE-BUILDER-R001`, `US-FEATURE-STORE-BUILDER-R001.1` to `.4`.
- **FR-002**: The workflow enforces no model training. Rows: `US-FEATURE-STORE-BUILDER-R002`.
- **FR-003**: The workflow has three failure recovery cases. Rows: `US-FEATURE-STORE-BUILDER-R003`, `US-FEATURE-STORE-BUILDER-R003.1` to `.3`.
- **FR-004**: The workflow declares specialist_ids and execution_mode. Rows: `US-FEATURE-STORE-BUILDER-R004`.

## Success Criteria

- **SC-001**: The workflow calls all four specialist skills in order. Rows: `US-FEATURE-STORE-BUILDER-R001.1` through `.4`.
- **SC-002**: The workflow does not train or select a model. Rows: `US-FEATURE-STORE-BUILDER-R002`.
- **SC-003**: All three failure recovery cases are present. Rows: `US-FEATURE-STORE-BUILDER-R003.1` through `.3`.

## Assumptions

- The quant-workflow-orchestrator agent is available to run this workflow.
- All four specialist skills are installed: quant-data-ingest, data-quality-auditor, data-dictionary-builder, dataset-profiler.
- The arbora graph_orchestrate interface is available for parallel execution.
- Market data is accessible through quant-data-ingest.

## Why a new spec

No spec owns the feature-store-builder workflow that assembles a curated, documented feature dataset from raw market data.

## Scope and interfaces

In scope: the feature-store-builder workflow skill and its four composed specialist skills.

Out of scope: the individual specialist skills, the Qlib backtesting engine, and model training or selection systems.
