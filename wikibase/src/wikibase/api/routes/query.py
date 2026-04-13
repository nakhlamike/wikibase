"""Query routes -- ask questions, get answers from the wiki."""

from fastapi import APIRouter, Depends, HTTPException, Query as QParam, Request
from sqlalchemy import func, select

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import (
    Envelope,
    PaginatedResponse,
    QueryLogResponse,
    QueryRequest,
    QueryResponse,
)
from wikibase.db.session import get_session
from wikibase.db.tables import QueryLogRow, TenantRow

router = APIRouter(prefix="/api/query", tags=["query"])


@router.post("", response_model=Envelope[QueryResponse])
def ask_question(
    body: QueryRequest,
    request: Request,
    tenant: TenantRow = Depends(get_tenant),
):
    """Submit a question and receive a synthesized answer with source citations.

    The query engine determines complexity automatically and selects the
    appropriate model tier (lookup / medium / complex).
    """
    config = request.app.state.config

    # Import the query engine lazily so the route module can be loaded even
    # when heavy ML deps are absent (e.g. during tests with mocked engine).
    try:
        from wikibase.engine.query import answer_question
        result = answer_question(
            tenant_id=tenant.id,
            question=body.question,
            max_sources=body.max_sources,
            config=config,
        )
        return Envelope(
            data=QueryResponse(
                answer=result.answer,
                tier=result.tier.value,
                sources=result.sources,
                pages_consulted=result.pages_consulted,
                model_used=result.model_used,
                tokens_in=result.tokens_in,
                tokens_out=result.tokens_out,
                cost=result.cost,
                cached=result.cached,
            )
        )
    except ImportError:
        raise HTTPException(
            status_code=501, detail="Query engine not available"
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.get("/history", response_model=Envelope[PaginatedResponse[QueryLogResponse]])
def query_history(
    page: int = 1,
    per_page: int = 20,
    tenant: TenantRow = Depends(get_tenant),
):
    """Return past queries with pagination, most recent first."""
    offset = (page - 1) * per_page

    with get_session() as session:
        total = session.execute(
            select(func.count(QueryLogRow.id)).where(
                QueryLogRow.tenant_id == tenant.id
            )
        ).scalar() or 0

        rows = (
            session.query(QueryLogRow)
            .filter_by(tenant_id=tenant.id)
            .order_by(QueryLogRow.created_at.desc())
            .offset(offset)
            .limit(per_page)
            .all()
        )

        items = [
            QueryLogResponse(
                id=r.id,
                question=r.question,
                answer=r.answer,
                tier=r.tier,
                pages_consulted=r.pages_consulted or [],
                model_used=r.model_used,
                cost=r.cost,
                created_at=r.created_at,
            )
            for r in rows
        ]

    return Envelope(
        data=PaginatedResponse(items=items, total=total, page=page, per_page=per_page)
    )
