#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

try:
    import mammoth
    import markdownify
    import pymupdf4llm
    from scion_sdk.utilities import get_logger
except ImportError:
    print("Error: Missing required dependencies for the 'document-converter' skill.")
    print(
        "Please install them by running: pip install 'universal-skills[document-converter]'"
    )
    sys.exit(1)

logger = get_logger(__name__)

# Maximum file size for DoS protection (100 MB).
MAX_FILE_SIZE_MB = 100


def _validate_file_size(path: Path) -> None:
    """Reject oversized files before parsing."""
    try:
        size = path.stat().st_size
    except OSError as exc:
        logger.warning("cannot stat %s: %s", path, exc)
        return
    limit_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
    if size > limit_bytes:
        logger.error(
            "File too large (%.1f MB > %d MB limit), skipping: %s",
            size / (1024 * 1024),
            MAX_FILE_SIZE_MB,
            path,
        )
        raise ValueError("File too large")


def convert_docx_to_md(docx_path: Path) -> str:
    """Converts a .docx file to markdown string preserving formatting."""
    _validate_file_size(docx_path)
    with open(docx_path, "rb") as docx_file:
        result = mammoth.convert_to_html(docx_file)
        html = result.value
        messages = result.messages
        for message in messages:
            logger.debug(f"Mammoth message: {message}")

        md = markdownify.markdownify(html, heading_style="ATX")
        # Cap output size to prevent memory exhaustion from huge documents.
        max_output_bytes = 10 * 1024 * 1024  # 10 MB
        if len(md.encode("utf-8")) > max_output_bytes:
            md = md[: max_output_bytes // 4] + "\n\n[... truncated — original document exceeds 10 MB output ...]"
        return md


def convert_pdf_to_md(pdf_path: Path) -> str:
    """Converts a .pdf file to markdown string preserving formatting."""
    _validate_file_size(pdf_path)
    return pymupdf4llm.to_markdown(str(pdf_path))


def convert_file(file_path: Path, output_dir: Path) -> bool:
    """Converts a single file to markdown."""
    suffix = file_path.suffix.lower()
    if suffix not in [".docx", ".doc", ".pdf"]:
        return False

    logger.info("Converting configured document")
    try:
        if suffix in [".docx", ".doc"]:
            # Note: .doc usually needs something like antiword or pandoc,
            # but python-docx only supports .docx natively.
            # For simplicity, we treat .doc as .docx and let python-docx error if it's actually old .doc
            try:
                content = convert_docx_to_md(file_path)
            except Exception as e:
                logger.error("Document conversion failed: %s", type(e).__name__)
                return False
        elif suffix == ".pdf":
            content = convert_pdf_to_md(file_path)

        output_file = output_dir / f"{file_path.stem}.md"
        output_file.write_text(content, encoding="utf-8")
        logger.info("Converted document saved")
        return True
    except Exception as e:
        logger.error("Document conversion failed: %s", type(e).__name__)
        return False


def main():
    parser = argparse.ArgumentParser(description="Bulk convert documents to Markdown")
    parser.add_argument("--path", required=True, help="Path to file or directory")
    parser.add_argument("--output-dir", "--output_dir", help="Output directory")
    parser.add_argument(
        "--recursive", action="store_true", help="Convert subdirectories"
    )

    args = parser.parse_args()

    source_path = Path(args.path)
    if not source_path.exists():
        logger.error("Configured source path was not found")
        sys.exit(1)

    output_dir = (
        Path(args.output_dir)
        if args.output_dir
        else source_path
        if source_path.is_dir()
        else source_path.parent
    )
    output_dir.mkdir(parents=True, exist_ok=True)

    if source_path.is_file():
        convert_file(source_path, output_dir)
    else:
        pattern = "**/*" if args.recursive else "*"
        files = [
            f
            for f in source_path.glob(pattern)
            if f.is_file() and f.suffix.lower() in [".docx", ".pdf"]
        ]

        if not files:
            logger.info("No supported documents found.")
            return

        success_count = 0
        for f in files:
            if convert_file(f, output_dir):
                success_count += 1

        logger.info(
            f"Successfully converted {success_count} out of {len(files)} files."
        )


if __name__ == "__main__":
    main()
