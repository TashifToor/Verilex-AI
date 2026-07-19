"""
Text extraction for uploaded documents.

Supports PDF (via PyMuPDF/fitz), DOCX (via python-docx), and plain text.
Used at upload time so document analysis, scam detection, and the legal
assistant can work off real document content instead of just a filename.
"""

import io
import logging

from core.exceptions import FileUploadException

logger = logging.getLogger(__name__)

# Text extraction is best-effort — cap how much we keep per document so a
# huge PDF doesn't blow up prompt sizes downstream.
MAX_EXTRACTED_CHARS = 50_000


def extract_text(file_bytes: bytes, file_type: str) -> str:
    """
    Extract plain text from a document's raw bytes.

    Args:
        file_bytes: Raw file content
        file_type: File extension (pdf, docx, txt, etc.) — case-insensitive

    Returns:
        Extracted text (truncated to MAX_EXTRACTED_CHARS). Empty string if
        the file type isn't supported for text extraction (e.g. images).

    Raises:
        FileUploadException: if the file is corrupt / unparseable.
    """
    ext = (file_type or "").lower().lstrip(".")

    try:
        if ext == "pdf":
            text = _extract_pdf(file_bytes)
        elif ext == "docx":
            text = _extract_docx(file_bytes)
        elif ext in ("txt", "md", "csv"):
            text = file_bytes.decode("utf-8", errors="ignore")
        else:
            # Images and other binary formats — no text extraction yet.
            logger.info(f"No text extractor for file type '{ext}' — skipping.")
            return ""

        return text[:MAX_EXTRACTED_CHARS]

    except FileUploadException:
        raise
    except Exception as e:
        logger.error(f"Failed to extract text from .{ext} file: {e}")
        raise FileUploadException(
            message=f"Could not read this .{ext} file — it may be corrupted or password-protected."
        )


def _extract_pdf(file_bytes: bytes) -> str:
    import fitz  # PyMuPDF

    text_parts = []
    with fitz.open(stream=file_bytes, filetype="pdf") as pdf:
        for page in pdf:
            text_parts.append(page.get_text())
    return "\n".join(text_parts).strip()


def _extract_docx(file_bytes: bytes) -> str:
    import docx

    document = docx.Document(io.BytesIO(file_bytes))
    paragraphs = [p.text for p in document.paragraphs if p.text.strip()]

    # Also pull text out of any tables in the document.
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    paragraphs.append(cell.text)

    return "\n".join(paragraphs).strip()