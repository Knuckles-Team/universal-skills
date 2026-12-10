# US-MARKET-MICROSTRUCTURE-SURVEILLANCE — Defensive market-surveillance pipeline

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `FINANCE-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/market-microstructure-surveillance/`
Part: skills.library — Skill library
Depends-on: quant-analyst specialist agent with emerald_exchange and emerald_signals tools.
Code: `tests/test_market_microstructure_surveillance.py`

## User Scenarios & Testing

### User Story 1 - Run defensive market-surveillance pipeline (Priority: P1)

A quant analyst needs a defensive pipeline that pulls a trailing order-flow/book window for a symbol, computes Kyle insider/stealth-trading scores (informed-flow share, detection hazard, legal-risk) via the engine surveillance_risk kernel, registers and backtests the signal so it self-weights, evaluates the adverse-selection quoting posture, and persists a SurveillanceSignal report. Detection + maker protection only — never trade concealment.

**Acceptance Scenarios**.

1. **Given** a target symbol, **When** the quant-analyst loads market-microstructure-surveillance, **Then** it pulls the trailing window (emerald_exchange_get_historical), scores the window (emerald_signals_surveillance, returns kyle_lambda/informed_share/detection_hazard/legal_risk_score), backtests the signal (discards signals with pbo <= 0.5), evaluates quoting posture (MarketMakingController + RiskGuard), and persists a SurveillanceSignal node with grounded_in edge to the source paper.

### User Story 2 - Enforce detection-only posture (Priority: P1)

The workflow is detection and maker-protection only — it never places live orders.

**Acceptance Scenarios**.

1. **Given** the workflow text, **When** the test reads the scope section, **Then** it finds the explicit "NOT a tool for concealing trades or evading regulators" and "never places live orders" prohibitions.

## Edge Cases

- Surveillance window empty: retry with different window size.
- Signal pbo <= 0.5: discard the signal.
- RiskGuard rejects the signal: note and continue.

## Requirements

- **FR-001**: The workflow invokes five steps. Rows: `US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R001`, `US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R001.1` to `.5`.
- **FR-002**: The workflow enforces detection-only posture (never places orders). Rows: `US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R002`.
- **FR-003**: The workflow persists SurveillanceSignal to the KG. Rows: `US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R003`.

## Success Criteria

- **SC-001**: The workflow computes Kyle scores, backtests, and persists. Rows: `US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R001.1` through `.5`.
- **SC-002**: No orders are placed. Rows: `US-MARKET-MICROSTRUCTURE-SURVEILLANCE-R002`.

## Assumptions

- The quant-analyst agent is available.
- emerald_exchange_* and emerald_signals_* tools are accessible.
- MarketMakingController and RiskGuard are available.
- graph_write is accessible.

## Why a new spec

No spec owns the market-microstructure-surveillance pipeline that runs defensive surveillance for Kyle insider/stealth-trading scores.

## Scope and interfaces

In scope: the surveillance workflow, its five steps, and the surveillance_risk engine kernel.

Out of scope: the exchange data feeds, the signal backtesting engine, and the graph database.
