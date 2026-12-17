# Contract — gap-finding-input

Provider: medulla MEDULLA-DECISION-ENGINE-R817.3
Consumer: universal-skills US-CONNECTOR-BUILDER-R038

## Wire shape

The engine's evolution loop turns a measured effect or an evaluation finding that a needed tool, source or join does not exist in the served fleet into a proposal naming the connector work (`MEDULLA-DECISION-ENGINE-R817.3`): the finding, the gap (a missing tool, source or join) and the work it needs (build, extend or wire). The connector-builder skill consumes that proposal as its scaffold brief (`US-CONNECTOR-BUILDER-R038`): the brief renders the finding's fields and the generation proceeds through the normal review path. Admission of the result into the served fleet is arbora's (`ARBORA-FLEET-R041.22`), behind human approval.

## Refusal codes

No new codes on this seam: a finding that names no gap never becomes a brief (the builder's own refusal); the proposal's approval and the fleet admission refusals are the engine's and arbora's.

## Authoritative types

The proposal and its finding fields are the engine's; the scaffold brief and the generated connector tree are the builder's (`scaffold_brief.py`, `scaffold_connector.py`).

## Test vectors

`tests/test_connector_builder_gap_finding_brief.py::test_a_gap_finding_becomes_the_scaffold_brief` (planned) proves the brief render; the engine proves the proposal in its decision-engine suite.
