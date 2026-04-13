"""Search engine combining PostgreSQL full-text search and pgvector.

Provides three search strategies:
- fulltext_search: PostgreSQL tsvector-based full-text search
- vector_search: pgvector cosine similarity search
- hybrid_search: Reciprocal rank fusion (RRF) combining both
"""

from __future__ import annotations

import logging
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import func, literal_column, text
from sqlalchemy.orm import Session

from wikibase.db.tables import WikiPageRow

logger = logging.getLogger(__name__)


def fulltext_search(
    session: Session,
    tenant_id: UUID,
    query: str,
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Full-text search using PostgreSQL tsvector.

    Uses ts_rank to score results against a plainto_tsquery. Searches across
    page title and content.

    Args:
        session: Active DB session.
        tenant_id: Tenant UUID.
        query: Search query string.
        limit: Maximum number of results.

    Returns:
        List of page dicts with id, title, slug, type, content, tags, sources,
        and a 'rank' score.
    """
    if not query.strip():
        return []

    # Build tsvector from title (weight A) and content (weight B)
    ts_vector = func.setweight(
        func.to_tsvector("english", WikiPageRow.title), "A"
    ).op("||")(
        func.setweight(
            func.to_tsvector("english", WikiPageRow.content), "B"
        )
    )

    ts_query = func.plainto_tsquery("english", query)

    rank = func.ts_rank(ts_vector, ts_query)

    rows = (
        session.query(
            WikiPageRow,
            rank.label("rank"),
        )
        .filter(
            WikiPageRow.tenant_id == tenant_id,
            ts_vector.op("@@")(ts_query),
        )
        .order_by(rank.desc())
        .limit(limit)
        .all()
    )

    return [_page_row_to_dict(page, float(score)) for page, score in rows]


def vector_search(
    session: Session,
    tenant_id: UUID,
    embedding: list[float],
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Vector similarity search using pgvector.

    Performs cosine distance search against page embeddings. Only returns
    pages that have embeddings.

    Args:
        session: Active DB session.
        tenant_id: Tenant UUID.
        embedding: Query embedding vector.
        limit: Maximum number of results.

    Returns:
        List of page dicts with id, title, slug, type, content, tags, sources,
        and a 'similarity' score (1 - cosine_distance).
    """
    if not embedding:
        return []

    # pgvector cosine distance operator: <=>
    # Similarity = 1 - distance
    distance = WikiPageRow.embedding.cosine_distance(embedding)

    rows = (
        session.query(
            WikiPageRow,
            (1 - distance).label("similarity"),
        )
        .filter(
            WikiPageRow.tenant_id == tenant_id,
            WikiPageRow.embedding.isnot(None),
        )
        .order_by(distance)
        .limit(limit)
        .all()
    )

    return [_page_row_to_dict(page, float(score)) for page, score in rows]


def hybrid_search(
    session: Session,
    tenant_id: UUID,
    query: str,
    embedding: list[float],
    limit: int = 10,
    rrf_k: int = 60,
) -> list[dict[str, Any]]:
    """Hybrid search combining full-text and vector search with RRF.

    Uses Reciprocal Rank Fusion (RRF) to merge rankings from both search
    methods. RRF score = sum(1 / (k + rank_i)) for each method.

    Args:
        session: Active DB session.
        tenant_id: Tenant UUID.
        query: Text search query.
        embedding: Query embedding vector.
        limit: Maximum number of results.
        rrf_k: RRF smoothing constant (default 60).

    Returns:
        List of page dicts sorted by combined RRF score.
    """
    # Get results from both methods (fetch more than needed for good fusion)
    fetch_limit = limit * 3

    ft_results = fulltext_search(session, tenant_id, query, limit=fetch_limit)
    vec_results = vector_search(session, tenant_id, embedding, limit=fetch_limit)

    # Build rank maps (page_id -> rank position, 1-indexed)
    ft_ranks: dict[str, int] = {}
    for i, result in enumerate(ft_results, 1):
        ft_ranks[str(result["id"])] = i

    vec_ranks: dict[str, int] = {}
    for i, result in enumerate(vec_results, 1):
        vec_ranks[str(result["id"])] = i

    # Collect all unique page IDs
    all_ids = set(ft_ranks.keys()) | set(vec_ranks.keys())

    # Compute RRF scores
    rrf_scores: dict[str, float] = {}
    for page_id in all_ids:
        score = 0.0
        if page_id in ft_ranks:
            score += 1.0 / (rrf_k + ft_ranks[page_id])
        if page_id in vec_ranks:
            score += 1.0 / (rrf_k + vec_ranks[page_id])
        rrf_scores[page_id] = score

    # Build result index from both result sets
    result_index: dict[str, dict[str, Any]] = {}
    for result in ft_results + vec_results:
        pid = str(result["id"])
        if pid not in result_index:
            result_index[pid] = result

    # Sort by RRF score and return top results
    sorted_ids = sorted(rrf_scores.keys(), key=lambda pid: rrf_scores[pid], reverse=True)

    results = []
    for pid in sorted_ids[:limit]:
        entry = result_index[pid].copy()
        entry["rrf_score"] = rrf_scores[pid]
        results.append(entry)

    return results


def _page_row_to_dict(page: WikiPageRow, score: float) -> dict[str, Any]:
    """Convert a WikiPageRow to a result dict."""
    return {
        "id": page.id,
        "title": page.title,
        "slug": page.slug,
        "type": page.type,
        "content": page.content,
        "tags": list(page.tags or []),
        "sources": list(page.sources or []),
        "score": score,
    }
