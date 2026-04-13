"""Image parser with OCR support.

Tries pytesseract for OCR; falls back to returning image metadata
(dimensions, format, EXIF) when OCR is unavailable.
"""

from __future__ import annotations

import logging
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Extract text from an image via OCR, or return metadata if OCR is unavailable."""
    metadata: dict = {"parser": "image", "filename": file_path.name}

    # Try to get image info with Pillow first (needed for both paths)
    image = _open_image(file_path)
    if image is not None:
        metadata["format"] = image.format or file_path.suffix.lstrip(".")
        metadata["width"] = image.width
        metadata["height"] = image.height
        metadata["mode"] = image.mode
        _extract_exif(image, metadata)

    # Attempt OCR with pytesseract
    ocr_text = _try_ocr(file_path, image)
    if ocr_text is not None:
        metadata["ocr"] = True
        text = f"# OCR Text from {file_path.name}\n\n{ocr_text}"
        if image is not None:
            image.close()
        return ParseResult(
            text=text,
            metadata=metadata,
            word_count=_count_words(ocr_text),
        )

    # No OCR available -- return metadata description
    metadata["ocr"] = False
    if image is not None:
        image.close()
        text = _build_metadata_description(file_path, metadata)
    else:
        text = (
            f"Image file: {file_path.name}\n\n"
            "Could not open image or perform OCR. "
            "Install Pillow and pytesseract for image text extraction."
        )

    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _open_image(file_path: Path):
    """Open an image with Pillow, or return None."""
    try:
        from PIL import Image

        img = Image.open(file_path)
        img.load()  # force read so errors surface now
        return img
    except ImportError:
        logger.debug("Pillow not installed")
    except Exception as exc:
        logger.warning("Failed to open image %s: %s", file_path.name, exc)
    return None


def _try_ocr(file_path: Path, image) -> str | None:
    """Run pytesseract OCR on the image and return text, or None."""
    try:
        import pytesseract

        if image is not None:
            text = pytesseract.image_to_string(image)
        else:
            # Try opening directly via pytesseract
            text = pytesseract.image_to_string(str(file_path))

        text = text.strip()
        if text:
            return text

        logger.debug("OCR returned empty text for %s", file_path.name)
        return None
    except ImportError:
        logger.debug("pytesseract not installed")
        return None
    except Exception as exc:
        logger.warning("OCR failed on %s: %s", file_path.name, exc)
        return None


def _extract_exif(image, metadata: dict) -> None:
    """Pull useful EXIF tags into metadata, ignoring errors."""
    try:
        from PIL.ExifTags import TAGS

        exif_data = image.getexif()
        if not exif_data:
            return

        interesting_tags = {
            "Make", "Model", "DateTime", "DateTimeOriginal",
            "Software", "ImageDescription", "Artist", "Copyright",
            "GPSInfo", "Orientation",
        }
        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, str(tag_id))
            if tag_name in interesting_tags:
                metadata[f"exif_{tag_name.lower()}"] = str(value)
    except Exception:
        pass


def _build_metadata_description(file_path: Path, metadata: dict) -> str:
    """Build a human-readable description from image metadata."""
    lines = [
        f"# Image: {file_path.name}",
        "",
        f"- **Format:** {metadata.get('format', 'unknown')}",
        f"- **Dimensions:** {metadata.get('width', '?')} x {metadata.get('height', '?')}",
        f"- **Color mode:** {metadata.get('mode', 'unknown')}",
    ]

    exif_keys = [k for k in metadata if k.startswith("exif_")]
    if exif_keys:
        lines.append("")
        lines.append("## EXIF Data")
        for key in sorted(exif_keys):
            label = key.replace("exif_", "").replace("_", " ").title()
            lines.append(f"- **{label}:** {metadata[key]}")

    lines.append("")
    lines.append(
        "(OCR not available. Install pytesseract and Tesseract for text extraction.)"
    )
    return "\n".join(lines)
