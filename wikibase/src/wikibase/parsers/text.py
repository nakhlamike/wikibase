"""Plain text and markdown passthrough parser.

Reads .txt, .md, .rst, .log, and similar text files as-is.
"""

from __future__ import annotations

import logging
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)

# Encodings to try in order
_ENCODINGS = ("utf-8", "utf-8-sig", "latin-1", "cp1252")


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Read a text file and return its contents.

    Tries multiple encodings to handle common non-UTF-8 files gracefully.
    """
    metadata: dict = {"parser": "text"}

    text: str | None = None
    used_encoding: str | None = None

    for enc in _ENCODINGS:
        try:
            text = file_path.read_text(encoding=enc)
            used_encoding = enc
            break
        except UnicodeDecodeError:
            continue
        except Exception as exc:
            return error_result(
                f"Failed to read '{file_path.name}': {exc}",
                metadata=metadata,
            )

    if text is None:
        return error_result(
            f"Could not decode '{file_path.name}' with any known encoding.",
            metadata=metadata,
        )

    metadata["encoding"] = used_encoding
    metadata["line_count"] = text.count("\n") + 1

    # Detect if markdown by extension
    if file_path.suffix.lower() in (".md", ".markdown", ".mdown", ".mkd"):
        metadata["format"] = "markdown"
    elif file_path.suffix.lower() in (".rst",):
        metadata["format"] = "restructuredtext"
    else:
        metadata["format"] = "plain"

    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )
