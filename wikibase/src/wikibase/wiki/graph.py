"""WikiGraph — extract, resolve, and traverse [[wikilinks]] across the wiki.

Provides the link-level view of the wiki: which pages link to which, what
links are broken, and what the full link graph looks like for a tenant.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from wikibase.db.tables import WikiLinkRow, WikiPageRow

logger = logging.getLogger(__name__)

# Pattern to extract [[wikilinks]] from markdown content.
# Matches [[Page Title]] and captures the inner text.
WIKILINK_PATTERN = re.compile(r"\[\[([^\]]+)\]\]")


class WikiGraph:
    """Manages the link graph for wiki pages.

    All methods operate within a provided SQLAlchemy session and are scoped
    to a single tenant.
    """

    @staticmethod
    def extract_wikilinks(content: str) -> list[str]:
        """Extract all [[wikilink]] targets from markdown content.

        Args:
            content: Markdown text potentially containing [[wikilinks]].

        Returns:
            List of unique link target titles, preserving first-seen order.
        """
        seen: set[str] = set()
        links: list[str] = []
        for match in WIKILINK_PATTERN.finditer(content):
            title = match.group(1).strip()
            if title and title not in seen:
                seen.add(title)
                links.append(title)
        return links

    @staticmethod
    def resolve_link(
        session: Session,
        tenant_id: UUID,
        target_title: str,
    ) -> Optional[UUID]:
        """Resolve a wikilink target title to a page ID.

        Performs case-insensitive matching against page titles within the tenant.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.
            target_title: The [[wikilink]] text to resolve.

        Returns:
            Page UUID if found, None otherwise.
        """
        row = (
            session.query(WikiPageRow.id)
            .filter(
                WikiPageRow.tenant_id == tenant_id,
                WikiPageRow.title.ilike(target_title),
            )
            .first()
        )
        return row.id if row else None

    @staticmethod
    def get_outbound_links(
        session: Session,
        tenant_id: UUID,
        page_id: UUID,
    ) -> list[dict[str, Any]]:
        """Get all outbound links from a page.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.
            page_id: Source page UUID.

        Returns:
            List of dicts with 'target_title', 'target_page_id' (may be None),
            and 'resolved' boolean.
        """
        rows = (
            session.query(WikiLinkRow)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.source_page_id == page_id,
            )
            .all()
        )
        return [
            {
                "target_title": row.target_title,
                "target_page_id": row.target_page_id,
                "resolved": row.target_page_id is not None,
            }
            for row in rows
        ]

    @staticmethod
    def get_inbound_links(
        session: Session,
        tenant_id: UUID,
        page_id: UUID,
    ) -> list[dict[str, Any]]:
        """Get all inbound links to a page.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.
            page_id: Target page UUID.

        Returns:
            List of dicts with 'source_page_id' and 'source_title'.
        """
        rows = (
            session.query(WikiLinkRow, WikiPageRow.title)
            .join(WikiPageRow, WikiLinkRow.source_page_id == WikiPageRow.id)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.target_page_id == page_id,
            )
            .all()
        )
        return [
            {
                "source_page_id": link_row.source_page_id,
                "source_title": page_title,
            }
            for link_row, page_title in rows
        ]

    @staticmethod
    def sync_links_for_page(
        session: Session,
        tenant_id: UUID,
        page_id: UUID,
        content: str,
    ) -> int:
        """Parse a page's content and sync its outbound links in the database.

        Removes stale links and adds new ones. Resolves targets to page IDs
        where possible.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.
            page_id: The page whose links to sync.
            content: Current markdown content of the page.

        Returns:
            Number of new links added.
        """
        # Extract current links from content
        target_titles = WikiGraph.extract_wikilinks(content)

        # Get existing outbound links
        existing = (
            session.query(WikiLinkRow)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.source_page_id == page_id,
            )
            .all()
        )
        existing_targets = {row.target_title: row for row in existing}

        # Remove links no longer in content
        for title, row in existing_targets.items():
            if title not in target_titles:
                session.delete(row)

        # Add new links
        new_count = 0
        for title in target_titles:
            if title not in existing_targets:
                target_page_id = WikiGraph.resolve_link(session, tenant_id, title)
                link = WikiLinkRow(
                    tenant_id=tenant_id,
                    source_page_id=page_id,
                    target_page_id=target_page_id,
                    target_title=title,
                )
                session.add(link)
                new_count += 1
            else:
                # Update resolution if it was previously unresolved
                existing_link = existing_targets[title]
                if existing_link.target_page_id is None:
                    resolved_id = WikiGraph.resolve_link(session, tenant_id, title)
                    if resolved_id:
                        existing_link.target_page_id = resolved_id

        session.flush()
        return new_count

    @staticmethod
    def build_full_graph(
        session: Session,
        tenant_id: UUID,
    ) -> dict[str, Any]:
        """Build the full link graph for a tenant.

        Returns a dict suitable for visualization or analysis, with nodes
        (pages) and edges (links).

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.

        Returns:
            Dict with 'nodes' (list of page info dicts) and 'edges'
            (list of link dicts with source/target IDs and titles).
        """
        # Get all pages
        pages = (
            session.query(WikiPageRow)
            .filter(WikiPageRow.tenant_id == tenant_id)
            .all()
        )
        nodes = [
            {
                "id": str(p.id),
                "title": p.title,
                "slug": p.slug,
                "type": p.type,
                "tags": list(p.tags or []),
            }
            for p in pages
        ]

        # Get all links
        links = (
            session.query(WikiLinkRow)
            .filter(WikiLinkRow.tenant_id == tenant_id)
            .all()
        )
        edges = [
            {
                "source_id": str(link.source_page_id),
                "target_id": str(link.target_page_id) if link.target_page_id else None,
                "target_title": link.target_title,
                "resolved": link.target_page_id is not None,
            }
            for link in links
        ]

        return {"nodes": nodes, "edges": edges}

    @staticmethod
    def find_orphan_pages(
        session: Session,
        tenant_id: UUID,
    ) -> list[dict[str, Any]]:
        """Find pages with no inbound links (orphans).

        Source pages are excluded since they are entry points by nature.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.

        Returns:
            List of dicts with 'id', 'title', 'type' for orphaned pages.
        """
        from sqlalchemy import and_, exists, not_

        # Subquery: pages that are targets of at least one link
        has_inbound = (
            session.query(WikiLinkRow.target_page_id)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.target_page_id.isnot(None),
            )
            .subquery()
        )

        orphans = (
            session.query(WikiPageRow)
            .filter(
                WikiPageRow.tenant_id == tenant_id,
                WikiPageRow.type != "source",  # Source pages are expected entry points
                ~WikiPageRow.id.in_(
                    session.query(has_inbound.c.target_page_id)
                ),
            )
            .all()
        )

        return [
            {"id": str(p.id), "title": p.title, "type": p.type}
            for p in orphans
        ]

    @staticmethod
    def find_broken_links(
        session: Session,
        tenant_id: UUID,
    ) -> list[dict[str, Any]]:
        """Find wikilinks that reference pages which do not exist.

        Args:
            session: Active DB session.
            tenant_id: Tenant UUID.

        Returns:
            List of dicts with 'source_page_id', 'source_title', 'target_title'.
        """
        rows = (
            session.query(WikiLinkRow, WikiPageRow.title)
            .join(WikiPageRow, WikiLinkRow.source_page_id == WikiPageRow.id)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.target_page_id.is_(None),
            )
            .all()
        )
        return [
            {
                "source_page_id": str(link_row.source_page_id),
                "source_title": page_title,
                "target_title": link_row.target_title,
            }
            for link_row, page_title in rows
        ]
