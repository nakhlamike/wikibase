"""Excel (.xlsx/.xls) parser using openpyxl.

Converts each sheet into a markdown table, preceded by a sheet-name heading.
"""

from __future__ import annotations

import logging
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Parse an Excel workbook and return all sheets as markdown tables."""
    try:
        from openpyxl import load_workbook
    except ImportError:
        return error_result(
            "openpyxl is not installed. Install with: pip install openpyxl",
            metadata={"parser": "xlsx"},
        )

    try:
        wb = load_workbook(str(file_path), read_only=True, data_only=True)
    except Exception as exc:
        return error_result(
            f"Failed to open '{file_path.name}': {exc}",
            metadata={"parser": "xlsx"},
        )

    metadata: dict = {
        "parser": "xlsx",
        "sheet_names": wb.sheetnames,
        "sheet_count": len(wb.sheetnames),
    }

    sections: list[str] = []

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        rows = _read_sheet(ws)
        if not rows:
            continue
        md = _rows_to_markdown(rows)
        sections.append(f"## {sheet_name}\n\n{md}")

    wb.close()

    if not sections:
        return ParseResult(
            text="(Empty workbook -- no data found in any sheet.)",
            metadata=metadata,
            word_count=0,
        )

    text = "\n\n".join(sections)
    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_MAX_ROWS = 5_000  # safety limit for very large sheets


def _read_sheet(ws) -> list[list[str]]:
    """Read a worksheet into a list of string rows, respecting _MAX_ROWS."""
    rows: list[list[str]] = []
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i >= _MAX_ROWS:
            rows.append([f"(... truncated at {_MAX_ROWS} rows ...)"])
            break
        cells = [_cell_to_str(c) for c in row]
        # Skip completely empty rows
        if any(cell != "" for cell in cells):
            rows.append(cells)
    return rows


def _cell_to_str(value) -> str:
    """Convert a cell value to a clean string."""
    if value is None:
        return ""
    return str(value).strip().replace("\n", " ").replace("|", "\\|")


def _rows_to_markdown(rows: list[list[str]]) -> str:
    """Convert a list of rows into a markdown table string."""
    if not rows:
        return ""

    col_count = max(len(r) for r in rows)
    # Pad short rows
    for r in rows:
        while len(r) < col_count:
            r.append("")

    lines: list[str] = []
    # Header
    lines.append("| " + " | ".join(rows[0]) + " |")
    lines.append("| " + " | ".join("---" for _ in range(col_count)) + " |")
    # Data
    for row in rows[1:]:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)
