"""AutoLinker — automatically add [[wikilinks]] to existing pages after ingest.

After new entity or concept pages are created, this module scans all pages in
the tenant's wiki to find mentions of the new entities/concepts and inserts
wikilinks where appropriate.
"""

from __future__ import annotations

import logging
import re
from uuid import UUID

from sqlalchemy.orm import Session

from wikibase.db.tables import WikiPageRow
from wikibase.wiki.graph import WikiGraph

logger = logging.getLogger(__name__)


class AutoLinker:
    """Scans wiki pages for mentions of new entities/concepts and adds wikilinks.

    This runs after every ingest to ensure the wiki stays densely linked.
    """

    @staticmethod
    def link_new_pages(
        session: Session,
        tenant_id: UUID,
        new_page_titles: list[str],
    ) -> int:
        """Scan all tenant pages for mentions of new page titles and add wikilinks.

        For each new page title, this method:
        1. Builds a regex pattern that matches the title as a standalone term
        2. Scans all other pages for occurrences not already wikilinked
        3. Wraps the first occurrence in each page with [[wikilink]] syntax
        4. Syncs the link graph for updated pages

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.
            new_page_titles: Titles of newly created pages.

        Returns:
            Total number of new links added across all pages.
        """
        if not new_page_titles:
            return 0

        # Get all pages for the tenant
        all_pages = (
            session.query(WikiPageRow)
            .filter(WikiPageRow.tenant_id == tenant_id)
            .all()
        )

        total_links_added = 0
        updated_page_ids: set[UUID] = set()

        for title in new_page_titles:
            links_for_title = AutoLinker._add_links_for_title(
                session, tenant_id, title, all_pages,
            )
            total_links_added += links_for_title["count"]
            updated_page_ids.update(links_for_title["updated_page_ids"])

        # Sync the link graph for all updated pages
        for page_id in updated_page_ids:
            page = session.query(WikiPageRow).get(page_id)
            if page:
                WikiGraph.sync_links_for_page(session, tenant_id, page.id, page.content)

        logger.info(
            "AutoLinker: added %d links for %d new titles across %d pages",
            total_links_added, len(new_page_titles), len(updated_page_ids),
        )
        return total_links_added

    @staticmethod
    def _add_links_for_title(
        session: Session,
        tenant_id: UUID,
        title: str,
        all_pages: list[WikiPageRow],
    ) -> dict:
        """Add [[wikilinks]] for a single title across all pages.

        Only links the FIRST unlinked mention per page to avoid over-linking.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.
            title: The page title to search for and link.
            all_pages: All WikiPageRow objects for the tenant.

        Returns:
            Dict with 'count' (links added) and 'updated_page_ids' (set of page UUIDs).
        """
        # Build a pattern that matches the title as a whole word,
        # but not when already inside [[...]] brackets.
        # We use a negative lookbehind for [[ and negative lookahead for ]].
        escaped_title = re.escape(title)
        pattern = re.compile(
            rf"(?<!\[\[)"          # Not preceded by [[
            rf"\b({escaped_title})\b"  # Whole word match of the title
            rf"(?!\]\])",          # Not followed by ]]
            re.IGNORECASE,
        )

        count = 0
        updated_page_ids: set[UUID] = set()

        for page in all_pages:
            # Skip the page itself — don't self-link
            if page.title.lower() == title.lower():
                continue

            # Check if the title is already linked in this page
            if f"[[{title}]]" in page.content:
                continue

            # Also check case-insensitive existing link
            existing_links = WikiGraph.extract_wikilinks(page.content)
            if any(link.lower() == title.lower() for link in existing_links):
                continue

            # Find and replace the first occurrence
            new_content, subs = pattern.subn(
                rf"[[{title}]]",
                page.content,
                count=1,  # Only first occurrence
            )

            if subs > 0:
                page.content = new_content
                page.updated_at = page.updated_at  # Mark as modified
                count += subs
                updated_page_ids.add(page.id)
                session.flush()

        return {"count": count, "updated_page_ids": updated_page_ids}

    @staticmethod
    def suggest_links(
        session: Session,
        tenant_id: UUID,
    ) -> list[dict]:
        """Find pages that mention other page titles but don't link to them.

        This is a diagnostic tool for lint — it identifies potential links
        that were missed.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.

        Returns:
            List of dicts with 'source_title', 'target_title', and 'snippet'.
        """
        pages = (
            session.query(WikiPageRow)
            .filter(WikiPageRow.tenant_id == tenant_id)
            .all()
        )

        suggestions = []
        page_titles = [p.title for p in pages]

        for page in pages:
            existing_links = WikiGraph.extract_wikilinks(page.content)
            existing_lower = {l.lower() for l in existing_links}

            for target_title in page_titles:
                if target_title.lower() == page.title.lower():
                    continue
                if target_title.lower() in existing_lower:
                    continue

                # Check if the title appears as a whole word in the content
                escaped = re.escape(target_title)
                match = re.search(
                    rf"\b{escaped}\b",
                    page.content,
                    re.IGNORECASE,
                )
                if match:
                    # Extract surrounding context
                    start = max(0, match.start() - 50)
                    end = min(len(page.content), match.end() + 50)
                    snippet = page.content[start:end].replace("\n", " ").strip()
                    if start > 0:
                        snippet = "..." + snippet
                    if end < len(page.content):
                        snippet = snippet + "..."

                    suggestions.append({
                        "source_title": page.title,
                        "target_title": target_title,
                        "snippet": snippet,
                    })

        return suggestions
