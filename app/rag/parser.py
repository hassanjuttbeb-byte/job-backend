"""Document parser utilities for CV files."""

from pathlib import Path

from docx import Document
from pypdf import PdfReader


def parse_pdf(file_path: str) -> str:
    """Extract text content from PDF using pypdf."""
    reader = PdfReader(file_path)
    pages_text: list[str] = []
    for page in reader.pages:
        pages_text.append(page.extract_text() or "")
    return "\n".join(pages_text).strip()


def parse_docx(file_path: str) -> str:
    """Extract text content from DOCX using python-docx."""
    document = Document(file_path)
    return "\n".join(paragraph.text for paragraph in document.paragraphs).strip()


def extract_text(file_path: str) -> str:
    """
    Extract raw text from supported CV file types.

    Supports PDF and DOCX formats.
    """
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"File not found: {file_path}")

    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return parse_pdf(file_path)
    if suffix == ".docx":
        return parse_docx(file_path)

    raise ValueError(f"Unsupported file extension: {suffix}")
