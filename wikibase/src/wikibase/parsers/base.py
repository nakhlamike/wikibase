"""Base parser protocol and shared utilities."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Protocol, runtime_checkable

from wikibase.models.document import ParseResult

logger = logging.getLogger(__name__)


@runtime_checkable
class Parser(Protocol):
    """Protocol that every document parser must satisfy."""

    def parse(self, file_path: Path, content_type: str) -> ParseResult:
        """Parse a file and return structured text with metadata.

        Args:
            file_path: Absolute path to the file on disk.
            content_type: MIME type or short identifier (e.g. "application/pdf").

        Returns:
            ParseResult with extracted text, metadata, and word count.
        """
        ...


def _count_words(text: str) -> int:
    """Return a simple whitespace-based word count."""
    return len(text.split())


def error_result(message: str, *, metadata: dict | None = None) -> ParseResult:
    """Build a ParseResult that carries an error description.

    Parsers should call this instead of raising so the pipeline can log the
    failure and continue with the next document.
    """
    return ParseResult(
        text=message,
        metadata={"error": True, **(metadata or {})},
        word_count=0,
    )
