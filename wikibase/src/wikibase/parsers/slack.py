"""Slack export JSON parser.

Reads Slack export files (individual channel JSON files or directories of
them) and converts the messages into readable markdown.

Slack exports have this structure:
    export/
        channel-name/
            2024-01-15.json
            2024-01-16.json
        users.json
        channels.json

Each daily JSON file is a list of message objects.
"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from wikibase.models.document import ParseResult
from wikibase.parsers.base import _count_words, error_result

logger = logging.getLogger(__name__)

_MAX_MESSAGES = 50_000  # safety limit


def parse(file_path: Path, content_type: str) -> ParseResult:
    """Parse a Slack export JSON file (single file of messages).

    Expects *file_path* to point to a single JSON file containing a list
    of Slack message objects.  For a full export directory, call this parser
    on each individual JSON file.
    """
    metadata: dict = {"parser": "slack"}

    try:
        raw = file_path.read_text(encoding="utf-8")
    except Exception as exc:
        return error_result(
            f"Failed to read '{file_path.name}': {exc}",
            metadata=metadata,
        )

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        return error_result(
            f"Invalid JSON in '{file_path.name}': {exc}",
            metadata=metadata,
        )

    # Handle different Slack export shapes
    if isinstance(data, list):
        messages = data
    elif isinstance(data, dict):
        # Could be a users.json, channels.json, or wrapper object
        if "messages" in data:
            messages = data["messages"]
        elif "name" in data and "members" in data:
            # This is a channels.json entry
            return _parse_channel_info(data, metadata)
        else:
            return error_result(
                f"Unrecognized Slack JSON structure in '{file_path.name}'.",
                metadata=metadata,
            )
    else:
        return error_result(
            f"Expected a JSON array or object in '{file_path.name}'.",
            metadata=metadata,
        )

    # Load user mapping if available (sibling users.json)
    users = _load_users(file_path)
    if users:
        metadata["user_count"] = len(users)

    # Infer channel name from directory
    channel_name = file_path.parent.name
    if channel_name and channel_name != file_path.parent.parent.name:
        metadata["channel"] = channel_name

    # Convert messages to readable text
    sections: list[str] = []
    if channel_name:
        sections.append(f"# Slack: #{channel_name}")
    else:
        sections.append(f"# Slack Messages: {file_path.name}")
    sections.append("")

    msg_count = 0
    for msg in messages:
        if not isinstance(msg, dict):
            continue
        if msg_count >= _MAX_MESSAGES:
            sections.append(f"\n(... truncated at {_MAX_MESSAGES} messages ...)")
            break

        formatted = _format_message(msg, users)
        if formatted:
            sections.append(formatted)
            msg_count += 1

    metadata["message_count"] = msg_count

    text = "\n".join(sections)
    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _load_users(file_path: Path) -> dict[str, str]:
    """Try to load a users.json from a sibling or parent directory.

    Returns a mapping of user_id -> display_name.
    """
    candidates = [
        file_path.parent / "users.json",
        file_path.parent.parent / "users.json",
    ]
    for path in candidates:
        if path.is_file():
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, list):
                    return {
                        u["id"]: u.get("real_name") or u.get("name", u["id"])
                        for u in data
                        if isinstance(u, dict) and "id" in u
                    }
            except Exception:
                continue
    return {}


def _format_message(msg: dict, users: dict[str, str]) -> str:
    """Format a single Slack message dict into a readable line."""
    # Skip subtypes that are not real messages
    subtype = msg.get("subtype", "")
    if subtype in ("channel_join", "channel_leave", "channel_topic", "channel_purpose"):
        return ""

    user_id = msg.get("user", "")
    username = users.get(user_id, user_id) if user_id else "unknown"
    text = msg.get("text", "").strip()
    ts = msg.get("ts", "")

    if not text:
        return ""

    # Replace user mentions: <@U12345> -> @username
    import re

    def _replace_mention(match):
        uid = match.group(1)
        return f"@{users.get(uid, uid)}"

    text = re.sub(r"<@(U[A-Z0-9]+)>", _replace_mention, text)

    # Format timestamp
    timestamp_str = ""
    if ts:
        try:
            dt = datetime.fromtimestamp(float(ts), tz=timezone.utc)
            timestamp_str = dt.strftime("%Y-%m-%d %H:%M")
        except (ValueError, OSError):
            timestamp_str = ts

    # Handle thread replies indicator
    reply_count = msg.get("reply_count", 0)
    thread_indicator = f" ({reply_count} replies)" if reply_count else ""

    # Handle attachments
    attachments = msg.get("files", [])
    attachment_text = ""
    if attachments:
        names = [a.get("name", "file") for a in attachments if isinstance(a, dict)]
        if names:
            attachment_text = f" [attached: {', '.join(names)}]"

    return (
        f"**{username}** [{timestamp_str}]{thread_indicator}:\n"
        f"{text}{attachment_text}\n"
    )


def _parse_channel_info(data: dict, metadata: dict) -> ParseResult:
    """Handle a channels.json or channel metadata object."""
    metadata["channel"] = data.get("name", "unknown")
    metadata["channel_id"] = data.get("id", "")

    lines = [
        f"# Slack Channel: #{data.get('name', 'unknown')}",
        "",
        f"**Purpose:** {data.get('purpose', {}).get('value', 'N/A')}",
        f"**Topic:** {data.get('topic', {}).get('value', 'N/A')}",
        f"**Members:** {len(data.get('members', []))}",
        f"**Created:** {data.get('created', 'unknown')}",
    ]

    text = "\n".join(lines)
    return ParseResult(
        text=text,
        metadata=metadata,
        word_count=_count_words(text),
    )
