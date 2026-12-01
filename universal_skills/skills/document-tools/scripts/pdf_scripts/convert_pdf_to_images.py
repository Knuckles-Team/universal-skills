try:
    from pdf2image import convert_from_path
    from pdf2image.exceptions import PDFInfoNotInstalledError
except ImportError:
    print("Error: Missing required dependencies for the 'document-tools' skill.")
    print(
        "Please install them by running: pip install 'universal-skills[document-tools]'"
    )
    import sys

    sys.exit(1)
import os
import sys

# Maximum allowed pages and file size for DoS protection.
MAX_PAGES = 500
MAX_FILE_SIZE_MB = 100


def _validate_pdf(pdf_path: str) -> None:
    """Validate PDF file before processing to prevent DoS."""
    try:
        size = os.path.getsize(pdf_path)
    except OSError as exc:
        print(f"Error: cannot stat {pdf_path}: {exc}")
        sys.exit(1)

    if size > MAX_FILE_SIZE_MB * 1024 * 1024:
        print(
            f"Error: PDF too large ({size / (1024 * 1024):.1f} MB). "
            f"Max allowed: {MAX_FILE_SIZE_MB} MB."
        )
        sys.exit(1)


def _count_pages(pdf_path: str) -> int:
    """Count pages in the PDF using pdfinfo (or fall back to 1)."""
    try:
        from subprocess import check_output, DEVNULL

        out = check_output(
            ["pdfinfo", pdf_path], stderr=DEVNULL, timeout=10
        ).decode(errors="replace")
        for line in out.splitlines():
            if line.lower().startswith("pages:"):
                return int(line.split(":", 1)[1].strip())
    except (FileNotFoundError, ValueError, subprocess.CalledProcessError, OSError):
        pass
    return 1  # fallback: assume single page


def _convert_with_page_limit(pdf_path, output_dir, max_dim=1000):
    """Convert PDF to images with DoS protection."""
    _validate_pdf(pdf_path)
    total_pages = _count_pages(pdf_path)
    if total_pages > MAX_PAGES:
        print(
            f"Error: PDF has {total_pages} pages. "
            f"Max allowed: {MAX_PAGES}. Refused to avoid resource exhaustion."
        )
        sys.exit(1)

    # Process pages in chunks of 50 to avoid loading the entire file into
    # memory at once (pdf2image.load_options defaults to all pages).
    converted = 0
    chunk_size = 50
    for start in range(0, total_pages, chunk_size):
        end = min(start + chunk_size, total_pages)
        images = convert_from_path(
            pdf_path, dpi=200, first_page=start + 1, last_page=end
        )
        for i, image in enumerate(images):
            width, height = image.size
            if width > max_dim or height > max_dim:
                scale_factor = min(max_dim / width, max_dim / height)
                new_width = int(width * scale_factor)
                new_height = int(height * scale_factor)
                image = image.resize((new_width, new_height))

            image_path = os.path.join(output_dir, f"page_{start + i + 1}.png")
            image.save(image_path)
            print(f"Saved page {start + i + 1} as {image_path} (size: {image.size})")
            converted += 1

    return converted


def convert(pdf_path, output_dir, max_dim=1000):
    try:
        converted = _convert_with_page_limit(pdf_path, output_dir, max_dim)
    except PDFInfoNotInstalledError:
        # pdfinfo not available — fall back to full conversion (may be large)
        images = convert_from_path(pdf_path, dpi=200)
        converted = _save_images(images, output_dir, max_dim)

    print(f"Converted {converted} pages to PNG images")


def _save_images(images, output_dir, max_dim):
    """Save a list of PIL images to disk."""
    count = 0
    for i, image in enumerate(images):
        width, height = image.size
        if width > max_dim or height > max_dim:
            scale_factor = min(max_dim / width, max_dim / height)
            new_width = int(width * scale_factor)
            new_height = int(height * scale_factor)
            image = image.resize((new_width, new_height))

        image_path = os.path.join(output_dir, f"page_{i + 1}.png")
        image.save(image_path)
        print(f"Saved page {i + 1} as {image_path} (size: {image.size})")
        count += 1
    return count


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: convert_pdf_to_images.py [input pdf] [output directory]")
        sys.exit(1)
    import subprocess  # noqa: F401 — used by _count_pages

    pdf_path = sys.argv[1]
    output_directory = sys.argv[2]
    convert(pdf_path, output_directory)
