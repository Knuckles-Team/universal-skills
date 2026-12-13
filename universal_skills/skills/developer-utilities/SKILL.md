---
name: developer-utilities
description: >-
  A consolidated suite of developer utilities including formatting, conversion,
  generation, cryptographic, and networking tools.
license: MIT
metadata:
  version: '1.9.0'
  spec_digest: '2b41a7e9d6593ee88c601e71d6e3387f92073b67697ef6840b7306e19a895867'
  version: '1.9.0'
  author: Knuckles-Team
  domain: system
  skill_type: skill
  tags: [development, utilities, parsing, tools, converter, generator, crypto, network]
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

<!-- spec:begin -->
## Goal

A consolidated suite of developer utilities including formatting, conversion, generation, cryptographic, and networking tools.

## Steps

1. Choose the script that matches the task. Run `ls scripts/`.
   - Run: `ls scripts/`
   - Verify: The right one (`dev_tools.py`, `converter_tools.py`, `generator_tools.py`, `crypto_tools.py`, `network_tools.py`) exists.
2. List the subcommands for the script. Run `python scripts/dev_tools.py --help`.
   - Run: `python scripts/dev_tools.py --help`
   - Verify: The subcommand you need appears.
3. Run the subcommand with its flags. Run for example `python scripts/network_tools.py subnet --cidr 192.168.1.0/24`.
   - Run: `python scripts/network_tools.py subnet --cidr 192.168.1.0/24`
   - Verify: The output is the expected value.
4. Cross-check the result for the task. For a conversion, run the inverse command, such as `python scripts/converter_tools.py base64 --help`.
   - Run: `python scripts/converter_tools.py base64 --help`
   - Verify: The round trip returns the input.

## Outputs

- The round trip returns the input.

## Tool actions

Required:
- none

Forbidden:
- none

## Error recovery

| Failure | Cause | Recovery |
| --- | --- | --- |
| Step 1 fails | The check did not hold: The right one (`dev_tools.py`, `converter_tools.py`, `generator_tools.py`, `crypto_tools.py`, `network_tools.py`) exists | Stop, read the output of `ls scripts/`, fix the input it names and run the step again. |
| Step 2 fails | The check did not hold: The subcommand you need appears | Stop, read the output of `python scripts/dev_tools.py --help`, fix the input it names and run the step again. |
| Step 3 fails | The check did not hold: The output is the expected value | Stop, read the output of `python scripts/network_tools.py subnet --cidr 192.168.1.0/24`, fix the input it names and run the step again. |
| Step 4 fails | The check did not hold: The round trip returns the input | Stop, read the output of `python scripts/converter_tools.py base64 --help`, fix the input it names and run the step again. |
<!-- spec:end -->

## Failure recovery

| Failure | Cause | Recovery |
|---------|-------|----------|
| `argument required` or unknown subcommand | Wrong flag name for the subcommand | Run `python scripts/<tool>.py <subcommand> --help` and use the listed flags |
| `ModuleNotFoundError` | A dependency is not installed | Install the named package with `pip install <package>` and rerun |
| Hash or token output is unexpected | Wrong algorithm or input quoting | Quote the input and set `--algorithm` explicitly, then compare with a known test vector |
