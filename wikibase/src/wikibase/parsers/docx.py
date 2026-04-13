"""Word document (.docx) parser using python-docx."""

from __future__ import annotations

import logging
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Extract text from a .docx file, preserving basic structure.

    Headings are emitted as markdown headings, tables as markdown tables,
    and paragraphs as plain text separated by blank lines.
    """
    try:
        from docx import Document as DocxDocument
    except ImportError:
        return error_result(
            "python-docx is not installed. Install with: pip install python-docx",
            metadata={"parser": "docx"},
        )

    try:
        doc = DocxDocument(str(file_path))
    except Exception as exc:
        return error_result(
            f"Failed to open '{file_path.name}': {exc}",
            metadata={"parser": "docx"},
        )

    metadata: dict = {"parser": "docx"}
    core = doc.core_properties
    if core.title:
        metadata["title"] = core.title
    if core.author:
        metadata["author"] = core.author
    if core.created:
        metadata["created"] = core.created.isoformat()

    sections: list[str] = []

    for element in doc.element.body:
        tag = element.tag.split("}")[-1]  # strip namespace

        if tag == "p":
            para = _find_paragraph(doc, element)
            if para is not None:
                sections.append(_format_paragraph(para))

        elif tag == "tbl":
            table = _find_table(doc, element)
            if table is not None:
                sections.append(_format_table(table))

    text = "\n\n".join(s for s in sections if s.strip())

    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _find_paragraph(doc, element):
    """Return the Paragraph object matching *element*, or None."""
    from docx.oxml.ns import qn

    for para in doc.paragraphs:
        if para._element is element:
            return para
    return None


def _find_table(doc, element):
    """Return the Table object matching *element*, or None."""
    for table in doc.tables:
        if table._element is element:
            return table
    return None


_HEADING_MAP = {
    "Heading 1": "# ",
    "Heading 2": "## ",
    "Heading 3": "### ",
    "Heading 4": "#### ",
    "Heading 5": "##### ",
    "Heading 6": "###### ",
    "Title": "# ",
    "Subtitle": "## ",
}


def _format_paragraph(para) -> str:
    """Convert a python-docx Paragraph to markdown-ish text."""
    style_name = para.style.name if para.style else ""
    prefix = _HEADING_MAP.get(style_name, "")
    text = para.text.strip()
    if not text:
        return ""
    # Detect list items
    if style_name.startswith("List"):
        return f"- {text}"
    return f"{prefix}{text}"


def _format_table(table) -> str:
    """Convert a python-docx Table to a markdown table."""
    rows: list[list[str]] = []
    for row in table.rows:
        cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
        rows.append(cells)

    if not rows:
        return ""

    # Build markdown table
    col_count = max(len(r) for r in rows)
    # Pad short rows
    for r in rows:
        while len(r) < col_count:
            r.append("")

    lines: list[str] = []
    # Header row
    lines.append("| " + " | ".join(rows[0]) + " |")
    lines.append("| " + " | ".join("---" for _ in rows[0]) + " |")
    # Data rows
    for row in rows[1:]:
        lines.append("| " + " | ".join(row) + " |")

    return "\n".join(lines)
