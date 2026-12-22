# Seam: parallel agents share one engine comparison

Governing spec: [spec.md](../spec.md).
Provider: medulla MEDULLA-DECISION-ENGINE-R707.7.2
Provider: meristem MERISTEM-HARNESS-CYCLE-R023.1
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R007.1
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R007.5
Consumer: universal-skills US-COMPARATIVE-ANALYSIS-R008

## Wire shape

The agents send the ops `open` (once), `add` (many) and `seal` (once) of the engine method `ComparisonRecord`. The call budget is the run plan of the harness.

## Refusal codes

`COMPARISON_REVISION_CONFLICT` makes an agent read the record again once. `COMPARISON_LEVEL_PENDING` names the part that is still open. `ACCESS_DENIED` refuses a review by an agent.

## Authoritative types

medulla `ComparisonOp` in `crates/medulla-decision-statistical-types/src/decision/comparison.rs`.

## Test vectors

`tests/test_comparative_analysis.py::test_the_seal_waits_for_every_part`.
