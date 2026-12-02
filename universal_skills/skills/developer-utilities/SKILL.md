---
name: developer-utilities
domain: system
skill_type: skill
description: >-
  A consolidated suite of developer utilities including formatting, conversion,
  generation, cryptographic, and networking tools.
license: MIT
tags: [development, utilities, parsing, tools, converter, generator, crypto, network]
metadata:
  spec_digest: 'e63e1693807194b663aafa03355f3c15c8a09c46d78462475bc52274c2e995fd'
  version: '1.7.0'
  author: Knuckles-Team
---
# Developer Utilities

## Overview

This skill provides a consolidated suite of tools modeled after IT-Tools, combining development, conversion, generation, cryptography, and network capabilities into a single interface.

## Capabilities / Tools

### Development & Parsing (`scripts/dev_tools.py`)
*   `jwt`: Parse and decode JWT tokens.
*   `sql-format`: Format/Prettify SQL queries.
*   `regex`: Test regular expressions against text.
*   `user-agent`: Parse User-Agent strings.
*   `json-minify`: Compress JSON.
*   `json-diff`: Unified diff of two JSON strings.

### Conversion (`scripts/converter_tools.py`)
*   `yaml-to-json`: Convert YAML formatted strings to JSON.
*   `json-to-toml`: Convert JSON formatted strings to TOML.
*   `base64`: Encode or decode text to/from Base64.
*   `binary`: Encode or decode text to/from Binary.
*   `url`: URL encode or decode a string.

### Generators (`scripts/generator_tools.py`)
*   `uuid`: Generate UUIDs (v1 or v4).
*   `ulid`: Generate ULIDs.
*   `token`: Generate secure random tokens.
*   `otp`: Generate 6-digit one-time passwords.
*   `password`: Generate secure passwords with custom character sets.
*   `lorem`: Generate Lorem Ipsum text.

### Cryptography (`scripts/crypto_tools.py`)
*   `bcrypt`: Generate or verify bcrypt hashes.
*   `hash-text`: Hash text using standard algorithms (md5, sha1, sha256).
*   `hmac-generator`: Generate HMAC hashes.
*   `rsa-key-pair-generator`: Generate RSA public and private key pairs.
*   `string-obfuscator`: Obfuscate text.

### Network (`scripts/network_tools.py`)
*   `subnet`: IPv4 Subnet Calculator.
*   `mac`: Generate a random MAC address.
*   `http-status`: Get information about an HTTP Status Code.

## Usage

Run the scripts in the `scripts/` directory with the desired command.

```bash
# Example executions
python scripts/dev_tools.py jwt --token "eyJhb..."
python scripts/converter_tools.py yaml-to-json --yaml "key: value"
python scripts/generator_tools.py uuid
python scripts/crypto_tools.py hash-text --text "hello world" --algorithm "sha256"
python scripts/network_tools.py subnet --cidr "192.168.1.0/24"
```

## Steps

1. Choose the script that matches the task.
   Run `ls scripts/`. Verify that the right one (`dev_tools.py`, `converter_tools.py`, `generator_tools.py`, `crypto_tools.py`, `network_tools.py`) exists.
2. List the subcommands for the script.
   Run `python scripts/dev_tools.py --help`. Verify that the subcommand you need appears.
3. Run the subcommand with its flags.
   Run for example `python scripts/network_tools.py subnet --cidr 192.168.1.0/24`. Verify that the output is the expected value.
4. Cross-check the result for the task.
   For a conversion, run the inverse command, such as `python scripts/converter_tools.py base64 --help`. Verify that the round trip returns the input.

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `argument required` or unknown subcommand | Wrong flag name for the subcommand | Run `python scripts/<tool>.py <subcommand> --help` and use the listed flags |
| `ModuleNotFoundError` | A dependency is not installed | Install the named package with `pip install <package>` and rerun |
| Hash or token output is unexpected | Wrong algorithm or input quoting | Quote the input and set `--algorithm` explicitly, then compare with a known test vector |

<!-- spec:begin -->
## Goal

Consolidated developer utilities: formatting, conversion, generation, crypto, networking

## Steps

1. Initialize academic-alpha-scanner
   - Run: `academic-alpha-scanner.setup`
   - Verify: All inputs available
2. Execute academic-alpha-scanner
   - Run: `academic-alpha-scanner.execute`
   - Verify: Output produced
3. Verify academic-alpha-scanner results
   - Run: `academic-alpha-scanner.verify`
   - Verify: Success criteria met
4. Complete step 1 of agent-browser
   - Run: `agent-browser.step_1`
   - Verify: Step 1 completes successfully
5. Complete step 2 of agent-browser
   - Run: `agent-browser.step_2`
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
| Step 4 fails | The check did not hold: Step 1 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
| Step 5 fails | The check did not hold: Step 2 completes successfully | - A page that changes between snapshot and interaction: the recovery re-snapshots for fresh refs. |
<!-- spec:end -->
