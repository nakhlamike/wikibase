"""CSV and TSV parser.

Reads delimiter-separated files and emits them as markdown tables.
Auto-detects the dialect (comma vs. tab) using csv.Sniffer.
"""

from __future__ import annotations

import csv
import io
import logging
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)

_MAX_ROWS = 10_000  # safety limit


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Parse a CSV or TSV file into a markdown table."""
    metadata: dict = {"parser": "csv"}

    try:
        raw = file_path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        return error_result(
            f"Failed to read '{file_path.name}': {exc}",
            metadata=metadata,
        )

    if not raw.strip():
        return ParseResult(
            text="(Empty file.)",
            metadata=metadata,
            word_count=0,
        )

    # Detect delimiter
    delimiter = _detect_delimiter(raw, file_path)
    metadata["delimiter"] = repr(delimiter)

    try:
        reader = csv.reader(io.StringIO(raw), delimiter=delimiter)
        rows: list[list[str]] = []
        for i, row in enumerate(reader):
            if i >= _MAX_ROWS:
                rows.append([f"(... truncated at {_MAX_ROWS} rows ...)"])
                break
            rows.append([c.strip().replace("|", "\\|") for c in row])
    except csv.Error as exc:
        return error_result(
            f"CSV parsing error in '{file_path.name}': {exc}",
            metadata=metadata,
        )

    if not rows:
        return ParseResult(
            text="(No rows found.)",
            metadata=metadata,
            word_count=0,
        )

    metadata["row_count"] = len(rows)
    metadata["column_count"] = max(len(r) for r in rows) if rows else 0

    text = _rows_to_markdown(rows)
    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _detect_delimiter(raw: str, file_path: Path) -> str:
    """Guess the delimiter -- prefer extension hint, then csv.Sniffer."""
    suffix = file_path.suffix.lower()
    if suffix in (".tsv", ".tab"):
        return "\t"
    if suffix == ".csv":
        # Still try Sniffer in case someone named a TSV .csv
        pass

    try:
        sample = raw[:8192]
        dialect = csv.Sniffer().sniff(sample, delimiters=",\t;|")
        return dialect.delimiter
    except csv.Error:
        return ","


def _rows_to_markdown(rows: list[list[str]]) -> str:
    """Build a markdown table from a list of string rows."""
    if not rows:
        return ""

    col_count = max(len(r) for r in rows)
    for r in rows:
        while len(r) < col_count:
            r.append("")

    lines: list[str] = []
    lines.append("| " + " | ".join(rows[0]) + " |")
    lines.append("| " + " | ".join("---" for _ in range(col_count)) + " |")
    for row in rows[1:]:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)
