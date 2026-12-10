# US-DOCUMENT-CONVERTER — Bulk convert office documents (.doc, .docx, .pdf) to Markdown

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DOCS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/document-converter/`
Part: skills.library — Skill library
Depends-on: Python docx-to-markdown, pdfplumber, pypdf scripts.
Code: `tests/test_document_converter.py`

## User Scanners & Testing

### User Story 1 - Bulk convert .doc, .docx, .pdf files to Markdown with high-fidelity formatting (Priority: P1)

A developer needs bulk convert office documents (.doc, .docx, .pdf) to Markdown format with high-fidelity formatting preservation (headers, tables, lists, bold, italics). Useful for building knowledge bases or preparing documents for LLM processing.

**Acceptance Scanners**.

1. **Given** a source directory of documents, ** When** the developer loads document-converter, ** Then** it converts documents (convert_documents tool with --path source-dir --output-dir output-dir, --recursive for subdirectories), preserves formatting (headers, tables, lists, bold, italics), and outputs Markdown files in the target directory.

## Edge Cases

- Source file corrupted: skip and note.
- Conversion fails: check file format and retry.
- Output directory missing: create it and retry.

## Requirements

- **FR-001**: The workflow supports .doc, .docx, and .pdf formats. Rows: `US-DOCUMENT-CONVERTER-R001`, `US-DOCUMENT-CONVERTER-R001.1` to `.3`.
- **FR-002**: The workflow preserves high-fidelity formatting. Rows: `US-DOCUMENT-CONVERTER-R002`.
- **FR-003**: The workflow supports recursive conversion. Rows: `US-DOCUMENT-CONVERTER-R003`.

## Success Criteria

- **SC-001**: The workflow converts all supported formats. Rows: `US-DOCUMENT-CONVERTER-R001.1` through `.3`.
- **SC-002**: High-fidelity formatting is preserved. Rows: `US-DOCUMENT-CONVERTER-R002`.

## Assumptions

- Python and conversion scripts are available.

## Why a new spec

No spec owns the document-converter skill that bulk converts office documents to Markdown.

## Scope and interfaces

In scope: the document-converter skill and its conversion steps.

Out of scope: the individual document files, the Python conversion scripts, and the Markdown output.
