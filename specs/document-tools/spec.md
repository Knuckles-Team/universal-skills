# US-DOCUMENT-TOOLS — Read, edit, analyze, or create PDF, spreadsheet, Word, PowerPoint, and Markdown

Owner: universal-skills. Cross-repo IDs: `PIPELINES-HARNESS-CYCLE-R093`, `DOCS-HARNESS-CYCLE-R093`.

## Delivery mapping

Component: `universal_skills/skills/document-tools/`
Part: skills.library — Skill library
Depends-on: pdf_scripts, spreadsheet_scripts, word_scripts, pptx_scripts, epub_scripts (subdirectories under scripts/).
Code: `tests/test_document_tools.py`

## User Scanners & Testing

### User Story 1 - Work with PDFs, spreadsheets, Word docs, PowerPoint, and Markdown (Priority: P1)

A developer needs to read, edit, analyze, or create document files: PDFs (reading, merging, splitting, OCR, forms, watermarks), Spreadsheets (.xlsx, .csv, DataFrames, formulas with zero errors), Word Documents (.docx), PowerPoint Presentations (.pptx), and Markdown to EPUB conversion.

**Acceptance Scanners**.

1. **Given** a document task, ** When** the developer loads document-tools, ** Then** it picks the capability (PDF: extract text/tables with pdfplumber, extract metadata with pypdf, create with reportlab, OCR with pytesseract, merge/split/rotate/add watermarks/fill forms/encrypt/decrypt, command-line tools: pdftotext, qpdf, pdftk, pdfimages), (Spreadsheet: read/write .xlsx/.csv, DataFrames, formulas with zero errors), (Word: read/edit .docx), (PowerPoint: read/edit .pptx), (Markdown to EPUB conversion).

## Edge Cases

- PDF extraction returns empty: check for image content and trigger OCR.
- Spreadsheet formula error: check formula syntax and fix.
- File format not supported: ask user for a supported format.

## Requirements

- **FR-001**: The workflow supports five document types. Rows: `US-DOCUMENT-TOOLS-R001`, `US-DOCUMENT-TOOLS-R001.1` to `.5`.
- **FR-002**: The workflow enforces zero errors in spreadsheet formulas. Rows: `US-DOCUMENT-TOOLS-R002`.
- **FR-003**: The workflow triggers OCR for scanned PDFs when text extraction returns empty. Rows: `US-DOCUMENT-TOOLS-R003`.

## Success Criteria

- **SC-001**: The workflow supports PDF, spreadsheet, Word, PowerPoint, and Markdown. Rows: `US-DOCUMENT-TOOLS-R001.1` through `.5`.
- **SC-002**: Spreadsheet formulas have zero errors. Rows: `US-DOCUMENT-TOOLS-R002`.

## Assumptions

- Python and script subdirectories are available under scripts/.

## Why a new spec

No spec owns the document-tools skill that works with PDFs, spreadsheets, Word, PowerPoint, and Markdown.

## Scope and interfaces

In scope: the document-tools skill and its five document types.

Out of scope: the individual document files, the script subdirectories, and the document formats.
