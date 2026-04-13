"""Document parser dispatch.

Provides :func:`parse_document` which auto-detects the file type and
delegates to the appropriate parser module.  Also exposes the ``PARSERS``
registry so callers can inspect supported formats.

Usage::

    from wikibase.parsers import parse_document

    result = parse_document(Path("report.pdf"))
    print(result.text[:200])
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable

from wikibase.models.document import ParseResult
from wikibase.parsers.base import Parser, error_result

logger = logging.getLogger(__name__)

# Type alias for the function each parser module exposes.
ParserFunc = Callable[[Path, str], ParseResult]

# ---------------------------------------------------------------------------
# Import individual parsers
# ---------------------------------------------------------------------------
from wikibase.parsers import (
    csv_parser,
    docx,
    email_parser,
    html,
    image,
    pdf,
    slack,
    text,
    xlsx,
)

# ---------------------------------------------------------------------------
# Parser registry: maps content-type keys to parser functions
# ---------------------------------------------------------------------------
PARSERS: dict[str, ParserFunc] = {
    # PDF
    "application/pdf": pdf.parse,
    "pdf": pdf.parse,
    # Word
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": docx.parse,
    "application/msword": docx.parse,
    "docx": docx.parse,
    "doc": docx.parse,
    # Excel
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": xlsx.parse,
    "application/vnd.ms-excel": xlsx.parse,
    "xlsx": xlsx.parse,
    "xls": xlsx.parse,
    # CSV / TSV
    "text/csv": csv_parser.parse,
    "text/tab-separated-values": csv_parser.parse,
    "csv": csv_parser.parse,
    "tsv": csv_parser.parse,
    # Plain text and markdown
    "text/plain": text.parse,
    "text/markdown": text.parse,
    "text/x-rst": text.parse,
    "txt": text.parse,
    "md": text.parse,
    "markdown": text.parse,
    "rst": text.parse,
    "log": text.parse,
    "ini": text.parse,
    "cfg": text.parse,
    "conf": text.parse,
    "yaml": text.parse,
    "yml": text.parse,
    "toml": text.parse,
    "json": text.parse,
    "xml": text.parse,
    "py": text.parse,
    "js": text.parse,
    "ts": text.parse,
    "sh": text.parse,
    "sql": text.parse,
    # HTML
    "text/html": html.parse,
    "html": html.parse,
    "htm": html.parse,
    # Email
    "message/rfc822": email_parser.parse,
    "eml": email_parser.parse,
    # Images
    "image/png": image.parse,
    "image/jpeg": image.parse,
    "image/gif": image.parse,
    "image/tiff": image.parse,
    "image/webp": image.parse,
    "image/bmp": image.parse,
    "png": image.parse,
    "jpg": image.parse,
    "jpeg": image.parse,
    "gif": image.parse,
    "tiff": image.parse,
    "tif": image.parse,
    "webp": image.parse,
    "bmp": image.parse,
    # Slack exports
    "slack": slack.parse,
}

# Extension -> content-type key lookup (used by _detect_content_type)
_EXTENSION_MAP: dict[str, str] = {
    ".pdf": "pdf",
    ".docx": "docx",
    ".doc": "doc",
    ".xlsx": "xlsx",
    ".xls": "xls",
    ".csv": "csv",
    ".tsv": "tsv",
    ".tab": "tsv",
    ".txt": "txt",
    ".md": "md",
    ".markdown": "md",
    ".mdown": "md",
    ".mkd": "md",
    ".rst": "rst",
    ".log": "log",
    ".ini": "ini",
    ".cfg": "cfg",
    ".conf": "conf",
    ".yaml": "yaml",
    ".yml": "yml",
    ".toml": "toml",
    ".json": "json",
    ".xml": "xml",
    ".py": "py",
    ".js": "js",
    ".ts": "ts",
    ".sh": "sh",
    ".sql": "sql",
    ".html": "html",
    ".htm": "htm",
    ".eml": "eml",
    ".png": "png",
    ".jpg": "jpg",
    ".jpeg": "jpeg",
    ".gif": "gif",
    ".tiff": "tiff",
    ".tif": "tif",
    ".webp": "webp",
    ".bmp": "bmp",
}


def parse_document(file_path: Path, content_type: str | None = None) -> ParseResult:
    """Parse a document, auto-detecting the type if *content_type* is not given.

    Args:
        file_path: Path to the file on disk.
        content_type: MIME type or short key (e.g. ``"pdf"``, ``"text/csv"``).
            When *None*, the type is inferred from the file extension.

    Returns:
        A :class:`ParseResult` with extracted text, metadata, and word count.
        On failure the result's ``metadata["error"]`` is ``True`` and
        ``text`` contains a human-readable error description.
    """
    file_path = Path(file_path)

    if not file_path.exists():
        return error_result(f"File not found: {file_path}")

    if not file_path.is_file():
        return error_result(f"Not a file: {file_path}")

    # Resolve content type
    if content_type is None:
        content_type = _detect_content_type(file_path)

    if content_type is None:
        return error_result(
            f"Cannot determine file type for '{file_path.name}'. "
            "Pass an explicit content_type.",
            metadata={"filename": file_path.name},
        )

    parser_fn = PARSERS.get(content_type)
    if parser_fn is None:
        return error_result(
            f"No parser registered for content type '{content_type}'.",
            metadata={"filename": file_path.name, "content_type": content_type},
        )

    logger.info("Parsing %s with content_type=%s", file_path.name, content_type)

    try:
        result = parser_fn(file_path, content_type)
    except Exception as exc:
        logger.exception("Unhandled error parsing %s", file_path.name)
        result = error_result(
            f"Unhandled parser error for '{file_path.name}': {exc}",
            metadata={"filename": file_path.name, "content_type": content_type},
        )

    return result


def _detect_content_type(file_path: Path) -> str | None:
    """Infer a content-type key from the file extension."""
    suffix = file_path.suffix.lower()
    return _EXTENSION_MAP.get(suffix)


__all__ = [
    "parse_document",
    "PARSERS",
    "ParseResult",
    "Parser",
]
