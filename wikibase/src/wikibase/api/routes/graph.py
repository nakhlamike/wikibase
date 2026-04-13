"""Graph visualization and dashboard statistics routes."""

from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import (
    Envelope,
    GraphEdge,
    GraphNode,
    GraphResponse,
    StatsResponse,
)
from wikibase.db.session import get_session
from wikibase.db.tables import (
    CostRecordRow,
    DocumentRow,
    IngestJobRow,
    QueryLogRow,
    TenantRow,
    WikiLinkRow,
    WikiPageRow,
)

router = APIRouter(prefix="/api", tags=["graph"])


@router.get("/graph", response_model=Envelope[GraphResponse])
def get_graph(tenant: TenantRow = Depends(get_tenant)):
    """Return the full link graph for visualization (nodes + edges).

    Each wiki page is a node; each wikilink is an edge.
    """
    with get_session() as session:
        pages = (
            session.query(WikiPageRow)
            .filter_by(tenant_id=tenant.id)
            .all()
        )
        page_id_map = {p.id: p for p in pages}

        nodes = [
            GraphNode(
                id=str(p.id),
                title=p.title,
                type=p.type,
                slug=p.slug,
            )
            for p in pages
        ]

        links = (
            session.query(WikiLinkRow)
            .filter_by(tenant_id=tenant.id)
            .all()
        )

        edges: list[GraphEdge] = []
        for link in links:
            if link.target_page_id and link.target_page_id in page_id_map:
                edges.append(
                    GraphEdge(
                        source=str(link.source_page_id),
                        target=str(link.target_page_id),
                        label=link.target_title,
                    )
                )

    return Envelope(data=GraphResponse(nodes=nodes, edges=edges))


@router.get("/stats", response_model=Envelope[StatsResponse])
def get_stats(tenant: TenantRow = Depends(get_tenant)):
    """Dashboard statistics for the current tenant."""
    with get_session() as session:
        total_documents = session.execute(
            select(func.count(DocumentRow.id)).where(DocumentRow.tenant_id == tenant.id)
        ).scalar() or 0

        total_pages = session.execute(
            select(func.count(WikiPageRow.id)).where(WikiPageRow.tenant_id == tenant.id)
        ).scalar() or 0

        total_links = session.execute(
            select(func.count(WikiLinkRow.id)).where(WikiLinkRow.tenant_id == tenant.id)
        ).scalar() or 0

        total_queries = session.execute(
            select(func.count(QueryLogRow.id)).where(QueryLogRow.tenant_id == tenant.id)
        ).scalar() or 0

        # Pages grouped by type.
        type_rows = session.execute(
            select(WikiPageRow.type, func.count().label("cnt"))
            .where(WikiPageRow.tenant_id == tenant.id)
            .group_by(WikiPageRow.type)
        ).all()
        pages_by_type = {r.type: r.cnt for r in type_rows}

        # Recent ingest jobs (last 10).
        recent_jobs = (
            session.query(IngestJobRow)
            .filter_by(tenant_id=tenant.id)
            .order_by(IngestJobRow.created_at.desc())
            .limit(10)
            .all()
        )
        recent_activity = [
            {
                "type": "ingest",
                "job_id": str(j.id),
                "document_id": str(j.document_id),
                "status": j.status,
                "pages_created": j.pages_created,
                "created_at": j.created_at.isoformat() if j.created_at else None,
            }
            for j in recent_jobs
        ]

    return Envelope(
        data=StatsResponse(
            total_documents=total_documents,
            total_pages=total_pages,
            total_links=total_links,
            total_queries=total_queries,
            pages_by_type=pages_by_type,
            recent_activity=recent_activity,
        )
    )
