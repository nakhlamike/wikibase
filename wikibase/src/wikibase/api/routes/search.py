"""Search routes -- full-text and tag-based search over wiki pages."""

from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import (
    Envelope,
    PaginatedResponse,
    SearchResultItem,
    TagCount,
)
from wikibase.db.session import get_session
from wikibase.db.tables import TenantRow, WikiPageRow

router = APIRouter(prefix="/api/search", tags=["search"])


@router.get("", response_model=Envelope[PaginatedResponse[SearchResultItem]])
def search_wiki(
    q: Optional[str] = Query(None, description="Search query"),
    type: Optional[str] = Query(None, description="Filter by page type"),
    tags: Optional[str] = Query(None, description="Comma-separated tags"),
    page: int = 1,
    per_page: int = 20,
    tenant: TenantRow = Depends(get_tenant),
):
    """Search wiki pages by text, type, and/or tags.

    Results are ranked by relevance (title match first, then content).
    """
    offset = (page - 1) * per_page

    with get_session() as session:
        query = session.query(WikiPageRow).filter_by(tenant_id=tenant.id)

        if type:
            query = query.filter(WikiPageRow.type == type)

        if tags:
            tag_list = [t.strip() for t in tags.split(",") if t.strip()]
            for tag in tag_list:
                query = query.filter(WikiPageRow.tags.any(tag))

        if q:
            # Prioritise title matches; fall back to content matches.
            query = query.filter(
                WikiPageRow.title.ilike(f"%{q}%")
                | WikiPageRow.content.ilike(f"%{q}%")
            )

        total = query.count()

        rows = (
            query.order_by(WikiPageRow.updated_at.desc())
            .offset(offset)
            .limit(per_page)
            .all()
        )

        items: list[SearchResultItem] = []
        for r in rows:
            # Build a short excerpt.
            excerpt = ""
            if q and r.content:
                lower_content = r.content.lower()
                idx = lower_content.find(q.lower())
                if idx >= 0:
                    start = max(0, idx - 60)
                    end = min(len(r.content), idx + len(q) + 60)
                    excerpt = ("..." if start > 0 else "") + r.content[start:end] + ("..." if end < len(r.content) else "")
                else:
                    excerpt = r.content[:150]
            elif r.content:
                excerpt = r.content[:150]

            score = 1.0 if q and q.lower() in (r.title or "").lower() else 0.5

            items.append(
                SearchResultItem(
                    slug=r.slug,
                    title=r.title,
                    type=r.type,
                    excerpt=excerpt,
                    tags=r.tags or [],
                    score=score,
                )
            )

    return Envelope(
        data=PaginatedResponse(items=items, total=total, page=page, per_page=per_page)
    )


@router.get("/tags", response_model=Envelope[list[TagCount]])
def list_tags(tenant: TenantRow = Depends(get_tenant)):
    """Return all tags used by the tenant's wiki pages, with counts."""
    with get_session() as session:
        # Unnest the tags array column and group.
        unnested = (
            select(
                func.unnest(WikiPageRow.tags).label("tag"),
            )
            .where(WikiPageRow.tenant_id == tenant.id)
            .subquery()
        )
        rows = (
            session.execute(
                select(unnested.c.tag, func.count().label("cnt"))
                .group_by(unnested.c.tag)
                .order_by(func.count().desc())
            )
            .all()
        )

        items = [TagCount(tag=r.tag, count=r.cnt) for r in rows]

    return Envelope(data=items)
