# US-DEVELOPER-UTILITIES — Consolidated developer utilities: formatting, conversion, generation, crypto, networking

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `SYSTEM-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/developer-utilities/`
Part: skills.library — Skill library
Depends-on: dev_tools.py, converter_tools.py, generator_tools.py, crypto_tools.py, network_tools.py (scripts).
Code: `tests/test_developer_utilities.py`

## User Scenarios & Testing

### User Story 1 - Use developer utilities suite for formatting, conversion, generation, crypto, networking (Priority: P1)

A developer needs a consolidated suite of utilities: JWT parsing, SQL formatting, regex testing, user-agent parsing, JSON minify/diff, YAML-to-JSON, JSON-to-TOML, base64, binary, URL encode/decode, UUID/ULID/token generation, and other cryptographic/network utilities.

**Acceptance Scenarios**.

1. **Given** a developer utility task, **When** the developer loads developer-utilities, ** Then** it picks the capability (dev_tools.py for JWT/SQL/regex/UA/JSON, converter_tools.py for YAML/JSON/TOML/base64/binary/URL, generator_tools.py for UUID/ULID/token), runs the appropriate script, and verifies the output (non-empty result, valid format).

## Edge Cases

- Script not found: check scripts/ directory and retry.
- Invalid input: fix input and retry.
- Output parsing fails: check format and retry.

## Requirements

- **FR-001**: The workflow supports five tool groups. Rows: `US-DEVELOPER-UTILITIES-R001`, `US-DEVELOPER-UTILITIES-R001.1` to `.4`.
- **FR-002**: The workflow verifies output validity. Rows: `US-DEVELOPER-UTILITIES-R002`.
- **FR-003**: The workflow has failure recovery cases. Rows: `US-DEVELOPER-UTILITIES-R003`.

## Success Criteria

- **SC-001**: The workflow uses all five tool groups. Rows: `US-DEVELOPER-UTILITIES-R001.1` through `.4`.
- **SC-002**: Output is validated after each tool. Rows: `US-DEVELOPER-UTILITIES-R002`.

## Assumptions

- Python3 and the scripts/ directory are available.

## Why a new spec

No spec owns the developer-utilities skill that provides consolidated developer utilities.

## Scope and interfaces

In scope: the developer-utilities skill and its five tool groups.

Out of scope: the individual utility scripts, the tool implementations, and the output formats.
