"""HTML parser using BeautifulSoup4 and html2text.

Extracts readable text from HTML documents, converting to markdown where
possible.  Falls back to raw tag stripping if html2text is not installed.
"""

from __future__ import annotations

import logging
import re
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Parse an HTML file into clean markdown / plain text."""
    metadata: dict = {"parser": "html"}

    try:
        raw = file_path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        return error_result(
            f"Failed to read '{file_path.name}': {exc}",
            metadata=metadata,
        )

    if not raw.strip():
        return ParseResult(text="(Empty HTML file.)", metadata=metadata, word_count=0)

    # Extract metadata from <head>
    _extract_head_metadata(raw, metadata)

    # Strategy 1: html2text (produces markdown)
    text = _try_html2text(raw)

    # Strategy 2: BeautifulSoup plain text extraction
    if text is None:
        text = _try_beautifulsoup(raw)

    # Strategy 3: crude regex tag stripping
    if text is None:
        text = _strip_tags(raw)

    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )


# ---------------------------------------------------------------------------
# Strategies
# ---------------------------------------------------------------------------


def _try_html2text(raw: str) -> str | None:
    try:
        import html2text

        h = html2text.HTML2Text()
        h.ignore_links = False
        h.ignore_images = False
        h.ignore_emphasis = False
        h.body_width = 0  # no wrapping
        result = h.handle(raw)
        if result and result.strip():
            return result.strip()
    except ImportError:
        logger.debug("html2text not installed, trying beautifulsoup")
    except Exception as exc:
        logger.warning("html2text failed: %s", exc)
    return None


def _try_beautifulsoup(raw: str) -> str | None:
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(raw, "html.parser")

        # Remove script and style elements
        for tag in soup(["script", "style", "noscript"]):
            tag.decompose()

        text = soup.get_text(separator="\n", strip=True)
        if text:
            # Collapse excessive blank lines
            text = re.sub(r"\n{3,}", "\n\n", text)
            return text.strip()
    except ImportError:
        logger.debug("beautifulsoup4 not installed, falling back to regex")
    except Exception as exc:
        logger.warning("beautifulsoup failed: %s", exc)
    return None


def _strip_tags(raw: str) -> str:
    """Last-resort: remove HTML tags with regex."""
    text = re.sub(r"<script[^>]*>.*?</script>", "", raw, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<style[^>]*>.*?</style>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"&nbsp;", " ", text)
    text = re.sub(r"&[a-z]+;", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


# ---------------------------------------------------------------------------
# Metadata helpers
# ---------------------------------------------------------------------------


def _extract_head_metadata(raw: str, metadata: dict) -> None:
    """Pull title and meta description from the HTML <head>."""
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(raw, "html.parser")
        title_tag = soup.find("title")
        if title_tag and title_tag.string:
            metadata["title"] = title_tag.string.strip()

        desc = soup.find("meta", attrs={"name": "description"})
        if desc and desc.get("content"):
            metadata["description"] = desc["content"].strip()

        author = soup.find("meta", attrs={"name": "author"})
        if author and author.get("content"):
            metadata["author"] = author["content"].strip()
    except ImportError:
        pass
    except Exception:
        pass
