"""Cost and usage tracking routes."""

from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import CostBreakdownItem, CostSummary, Envelope
from wikibase.db.session import get_session
from wikibase.db.tables import CostRecordRow, TenantRow

router = APIRouter(prefix="/api/costs", tags=["costs"])


@router.get("", response_model=Envelope[CostSummary])
def get_cost_summary(
    days: int = Query(30, description="Number of days to aggregate"),
    tenant: TenantRow = Depends(get_tenant),
):
    """Return aggregated cost totals for the current billing period."""
    period_end = datetime.utcnow()
    period_start = period_end - timedelta(days=days)

    with get_session() as session:
        row = session.execute(
            select(
                func.coalesce(func.sum(CostRecordRow.cost), 0.0).label("total_cost"),
                func.coalesce(func.sum(CostRecordRow.tokens_in), 0).label("total_tokens_in"),
                func.coalesce(func.sum(CostRecordRow.tokens_out), 0).label("total_tokens_out"),
            ).where(
                CostRecordRow.tenant_id == tenant.id,
                CostRecordRow.created_at >= period_start,
                CostRecordRow.created_at <= period_end,
            )
        ).one()

    return Envelope(
        data=CostSummary(
            total_cost=float(row.total_cost),
            total_tokens_in=int(row.total_tokens_in),
            total_tokens_out=int(row.total_tokens_out),
            period_start=period_start,
            period_end=period_end,
        )
    )


@router.get("/breakdown", response_model=Envelope[list[CostBreakdownItem]])
def get_cost_breakdown(
    days: int = Query(30, description="Number of days to aggregate"),
    tenant: TenantRow = Depends(get_tenant),
):
    """Return per-operation, per-model cost breakdown."""
    period_start = datetime.utcnow() - timedelta(days=days)

    with get_session() as session:
        rows = session.execute(
            select(
                CostRecordRow.operation,
                CostRecordRow.model,
                func.sum(CostRecordRow.cost).label("total_cost"),
                func.sum(CostRecordRow.tokens_in).label("total_tokens_in"),
                func.sum(CostRecordRow.tokens_out).label("total_tokens_out"),
                func.count().label("cnt"),
            )
            .where(
                CostRecordRow.tenant_id == tenant.id,
                CostRecordRow.created_at >= period_start,
            )
            .group_by(CostRecordRow.operation, CostRecordRow.model)
            .order_by(func.sum(CostRecordRow.cost).desc())
        ).all()

        items = [
            CostBreakdownItem(
                operation=r.operation,
                model=r.model,
                total_cost=float(r.total_cost),
                total_tokens_in=int(r.total_tokens_in),
                total_tokens_out=int(r.total_tokens_out),
                count=r.cnt,
            )
            for r in rows
        ]

    return Envelope(data=items)
