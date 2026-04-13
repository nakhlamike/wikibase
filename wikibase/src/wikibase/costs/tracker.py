"""CostTracker — records per-call LLM costs to the database.

Sits between the LLM client and the database, logging every API call's
token usage and dollar cost for per-tenant billing and usage analysis.
"""

from __future__ import annotations

import logging
from uuid import UUID

from wikibase.config import WikiBaseConfig
from wikibase.db.repos import CostRepo
from wikibase.db.session import get_session
from wikibase.llm.client import LLMUsage

logger = logging.getLogger(__name__)


class CostTracker:
    """Records LLM API call costs to the database.

    Operates independently of the main session — each record() call
    opens its own session to ensure cost data is persisted even if
    the caller's transaction rolls back.
    """

    def __init__(self, config: WikiBaseConfig):
        self._enabled = config.cost_tracking_enabled

    def record(
        self,
        tenant_id: UUID,
        operation: str,
        usage: LLMUsage,
    ) -> None:
        """Record cost for a single LLM API call.

        Args:
            tenant_id: Tenant UUID.
            operation: Operation type (e.g., 'ingest', 'query', 'lint', 'embed').
            usage: LLMUsage from the API call.
        """
        if not self._enabled:
            return

        try:
            with get_session() as session:
                repo = CostRepo(session, tenant_id)
                repo.record(
                    operation=operation,
                    model=usage.model,
                    tokens_in=usage.tokens_in,
                    tokens_out=usage.tokens_out,
                    cost=usage.cost,
                )
            logger.debug(
                "Cost recorded: tenant=%s op=%s model=%s cost=$%.4f",
                tenant_id, operation, usage.model, usage.cost,
            )
        except Exception:
            # Cost tracking failures should never break the main pipeline
            logger.exception("Failed to record cost for tenant %s", tenant_id)

    def get_costs(
        self,
        tenant_id: UUID,
        period: str = "month",
        operation: str | None = None,
    ) -> dict:
        """Get aggregated costs for a tenant.

        Args:
            tenant_id: Tenant UUID.
            period: Time period — 'day', 'week', 'month', or 'all'.
            operation: Optional operation type filter.

        Returns:
            Dict with total_cost, total_tokens_in, total_tokens_out,
            and per-model breakdown.
        """
        with get_session() as session:
            repo = CostRepo(session, tenant_id)
            return repo.sum_costs(period=period, operation=operation)
