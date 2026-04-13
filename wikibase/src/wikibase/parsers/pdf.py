"""PDF parser using pymupdf4llm for high-quality markdown extraction."""

from __future__ import annotations

import logging
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Extract text from a PDF file using pymupdf4llm.

    Falls back to basic PyMuPDF text extraction if pymupdf4llm is
    unavailable, and to pdfplumber as a last resort.
    """
    text = ""
    page_count: int | None = None
    metadata: dict = {"parser": "pdf"}

    # Strategy 1: pymupdf4llm (best quality -- produces markdown)
    try:
        import pymupdf4llm

        text = pymupdf4llm.to_markdown(str(file_path))
        # Grab page count via pymupdf
        try:
            import pymupdf

            with pymupdf.open(str(file_path)) as doc:
                page_count = len(doc)
                metadata["title"] = doc.metadata.get("title", "")
                metadata["author"] = doc.metadata.get("author", "")
        except Exception:
            pass

        if text.strip():
            return ParseResult(
                text=text,
                metadata=metadata,
                page_count=page_count,
                word_count=_count_words(text),
            )
    except ImportError:
        logger.debug("pymupdf4llm not installed, trying fallback extractors")
    except Exception as exc:
        logger.warning("pymupdf4llm failed on %s: %s", file_path.name, exc)

    # Strategy 2: plain PyMuPDF text extraction
    try:
        import pymupdf

        with pymupdf.open(str(file_path)) as doc:
            page_count = len(doc)
            metadata["title"] = doc.metadata.get("title", "")
            metadata["author"] = doc.metadata.get("author", "")
            pages: list[str] = []
            for page in doc:
                page_text = page.get_text()
                if page_text:
                    pages.append(page_text)
            text = "\n\n".join(pages)

        if text.strip():
            return ParseResult(
                text=text,
                metadata=metadata,
                page_count=page_count,
                word_count=_count_words(text),
            )
    except ImportError:
        logger.debug("pymupdf not installed, trying pdfplumber")
    except Exception as exc:
        logger.warning("pymupdf failed on %s: %s", file_path.name, exc)

    # Strategy 3: pdfplumber
    try:
        import pdfplumber

        pages_text: list[str] = []
        with pdfplumber.open(file_path) as pdf:
            page_count = len(pdf.pages)
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            text = "\n\n".join(pages_text)

        if text.strip():
            return ParseResult(
                text=text,
                metadata=metadata,
                page_count=page_count,
                word_count=_count_words(text),
            )
    except ImportError:
        logger.debug("pdfplumber not installed")
    except Exception as exc:
        logger.warning("pdfplumber failed on %s: %s", file_path.name, exc)

    return error_result(
        f"Failed to parse PDF '{file_path.name}': no working PDF library found or file is unreadable.",
        metadata=metadata,
    )
