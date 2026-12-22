# Seam: the connector builder lives in the SDK

Provider: scion-sdk SCION-CONNECTOR-BUILDER-R015.6
Consumer: universal-skills US-CONNECTOR-BUILDER-R038
Provider: scion-sdk SCION-CONNECTOR-BUILDER-R048
Consumer: universal-skills US-CONNECTOR-BUILDER-R038

## Wire shape

The SDK package installs the command `scion-connector` and the skill `connector-builder`. This repository ships no skill, script or dependency group of that name.

## Refusal codes

None. A lookup of the old name returns no path.

## Authoritative types

`scion_sdk/connector_builder/` and `scion_sdk/skills/connector-builder/SKILL.md` of the SDK.

## Test vectors

`tests/test_connector_builder_retirement.py::test_retired_builders_are_not_discoverable`.
