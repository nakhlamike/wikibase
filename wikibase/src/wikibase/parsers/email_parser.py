"""Email (.eml) parser using Python's built-in email module.

Extracts headers, body text (plain or HTML), and attachment metadata.
"""

from __future__ import annotations

import email
import email.policy
import logging
from email.message import EmailMessage
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Parse a .eml file and extract headers + body text."""
    metadata: dict = {"parser": "email"}

    try:
        raw = file_path.read_bytes()
    except Exception as exc:
        return error_result(
            f"Failed to read '{file_path.name}': {exc}",
            metadata=metadata,
        )

    try:
        msg = email.message_from_bytes(raw, policy=email.policy.default)
    except Exception as exc:
        return error_result(
            f"Failed to parse email '{file_path.name}': {exc}",
            metadata=metadata,
        )

    # Extract headers
    metadata["subject"] = str(msg.get("Subject", ""))
    metadata["from"] = str(msg.get("From", ""))
    metadata["to"] = str(msg.get("To", ""))
    metadata["date"] = str(msg.get("Date", ""))
    metadata["cc"] = str(msg.get("Cc", ""))
    metadata["message_id"] = str(msg.get("Message-ID", ""))

    # Build readable output
    sections: list[str] = []
    sections.append(f"# Email: {metadata['subject']}")
    sections.append("")
    sections.append(f"**From:** {metadata['from']}")
    sections.append(f"**To:** {metadata['to']}")
    if metadata["cc"]:
        sections.append(f"**Cc:** {metadata['cc']}")
    sections.append(f"**Date:** {metadata['date']}")
    sections.append("")
    sections.append("---")
    sections.append("")

    # Extract body
    body = _extract_body(msg)
    if body:
        sections.append(body)

    # List attachments
    attachments = _list_attachments(msg)
    if attachments:
        metadata["attachment_count"] = len(attachments)
        sections.append("")
        sections.append("---")
        sections.append("")
        sections.append("## Attachments")
        for att in attachments:
            sections.append(f"- {att['filename']} ({att['content_type']}, {att['size']} bytes)")

    text = "\n".join(sections)
    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _extract_body(msg: EmailMessage) -> str:
    """Get the best text body from an email message."""
    # Try plain text first
    body = msg.get_body(preferencelist=("plain",))
    if body is not None:
        content = body.get_content()
        if isinstance(content, str) and content.strip():
            return content.strip()

    # Fall back to HTML body, convert to text
    body = msg.get_body(preferencelist=("html",))
    if body is not None:
        html_content = body.get_content()
        if isinstance(html_content, str) and html_content.strip():
            return _html_to_text(html_content)

    # Walk all parts looking for text
    if msg.is_multipart():
        for part in msg.walk():
            ctype = part.get_content_type()
            if ctype == "text/plain":
                try:
                    payload = part.get_content()
                    if isinstance(payload, str) and payload.strip():
                        return payload.strip()
                except Exception:
                    continue

    return "(No readable body text found.)"


def _html_to_text(html: str) -> str:
    """Convert HTML body to readable text."""
    # Try html2text
    try:
        import html2text

        h = html2text.HTML2Text()
        h.ignore_links = False
        h.body_width = 0
        return h.handle(html).strip()
    except ImportError:
        pass

    # Try BeautifulSoup
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)
    except ImportError:
        pass

    # Crude fallback
    import re

    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _list_attachments(msg: EmailMessage) -> list[dict]:
    """Return metadata for each attachment in the message."""
    attachments: list[dict] = []
    for part in msg.walk():
        disposition = part.get_content_disposition()
        if disposition == "attachment" or (
            disposition == "inline" and part.get_filename()
        ):
            filename = part.get_filename() or "unnamed"
            payload = part.get_payload(decode=True)
            attachments.append(
                {
                    "filename": filename,
                    "content_type": part.get_content_type(),
                    "size": len(payload) if payload else 0,
                }
            )
    return attachments
