"""Wiki page browsing routes."""

from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import (
    Envelope,
    PageResponse,
    PageSummaryResponse,
    PageVersionResponse,
    PaginatedResponse,
)
from wikibase.db.session import get_session
from wikibase.db.tables import PageVersionRow, TenantRow, WikiLinkRow, WikiPageRow

router = APIRouter(prefix="/api/pages", tags=["pages"])


@router.get("", response_model=Envelope[PaginatedResponse[PageSummaryResponse]])
def list_pages(
    page: int = 1,
    per_page: int = 20,
    type: Optional[str] = Query(None, description="Filter by page type"),
    tags: Optional[str] = Query(None, description="Comma-separated tags to filter by"),
    search: Optional[str] = Query(None, description="Full-text search in title"),
    tenant: TenantRow = Depends(get_tenant),
):
    """List wiki pages with optional filtering and pagination."""
    offset = (page - 1) * per_page

    with get_session() as session:
        q = session.query(WikiPageRow).filter_by(tenant_id=tenant.id)

        if type:
            q = q.filter(WikiPageRow.type == type)

        if tags:
            tag_list = [t.strip() for t in tags.split(",") if t.strip()]
            for tag in tag_list:
                q = q.filter(WikiPageRow.tags.any(tag))

        if search:
            q = q.filter(WikiPageRow.title.ilike(f"%{search}%"))

        total = q.count()

        rows = (
            q.order_by(WikiPageRow.updated_at.desc())
            .offset(offset)
            .limit(per_page)
            .all()
        )

        items = [
            PageSummaryResponse(
                id=r.id,
                title=r.title,
                slug=r.slug,
                type=r.type,
                tags=r.tags or [],
                created_at=r.created_at,
                updated_at=r.updated_at,
            )
            for r in rows
        ]

    return Envelope(
        data=PaginatedResponse(items=items, total=total, page=page, per_page=per_page)
    )


@router.get("/{slug}", response_model=Envelope[PageResponse])
def get_page(slug: str, tenant: TenantRow = Depends(get_tenant)):
    """Retrieve a single wiki page by slug, including its link graph."""
    with get_session() as session:
        row = (
            session.query(WikiPageRow)
            .filter_by(tenant_id=tenant.id, slug=slug)
            .first()
        )
        if row is None:
            raise HTTPException(status_code=404, detail="Page not found")

        # Outbound links: pages this page links to.
        outbound = (
            session.query(WikiLinkRow.target_title)
            .filter_by(source_page_id=row.id)
            .all()
        )
        outbound_titles = [o[0] for o in outbound]

        # Inbound links: pages that link to this page.
        inbound = (
            session.query(WikiPageRow.title)
            .join(WikiLinkRow, WikiLinkRow.source_page_id == WikiPageRow.id)
            .filter(WikiLinkRow.target_page_id == row.id)
            .all()
        )
        inbound_titles = [i[0] for i in inbound]

        return Envelope(
            data=PageResponse(
                id=row.id,
                title=row.title,
                slug=row.slug,
                type=row.type,
                content=row.content,
                tags=row.tags or [],
                sources=row.sources or [],
                created_at=row.created_at,
                updated_at=row.updated_at,
                outbound_links=outbound_titles,
                inbound_links=inbound_titles,
            )
        )


@router.get("/{slug}/history", response_model=Envelope[list[PageVersionResponse]])
def get_page_history(slug: str, tenant: TenantRow = Depends(get_tenant)):
    """Return the version history for a wiki page."""
    with get_session() as session:
        page = (
            session.query(WikiPageRow)
            .filter_by(tenant_id=tenant.id, slug=slug)
            .first()
        )
        if page is None:
            raise HTTPException(status_code=404, detail="Page not found")

        versions = (
            session.query(PageVersionRow)
            .filter_by(page_id=page.id)
            .order_by(PageVersionRow.created_at.desc())
            .all()
        )

        items = [
            PageVersionResponse(
                id=v.id,
                page_id=v.page_id,
                content=v.content,
                created_at=v.created_at,
            )
            for v in versions
        ]

    return Envelope(data=items)
