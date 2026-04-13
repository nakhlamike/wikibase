"""Repository classes for database operations.

Every repository is scoped to a tenant and takes a session at construction time.
This ensures all queries are tenant-isolated and the session lifecycle is
managed by the caller (typically a context manager from db.session).
"""

from __future__ import annotations

import hashlib
import logging
import secrets
from datetime import datetime, timedelta
from typing import Any, Optional
from uuid import UUID, uuid4

from sqlalchemy import and_, func
from sqlalchemy.orm import Session

from wikibase.db.tables import (
    CostRecordRow,
    DocumentRow,
    IngestJobRow,
    QueryLogRow,
    TenantRow,
    WikiPageRow,
)
from wikibase.models.document import Document, DocumentStatus
from wikibase.models.job import IngestJob, JobStatus
from wikibase.models.page import PageType, WikiPage
from wikibase.models.query import QueryLog, QueryTier
from wikibase.models.tenant import Tenant

logger = logging.getLogger(__name__)


def _hash_api_key(api_key: str) -> str:
    """Hash an API key for storage using SHA-256."""
    return hashlib.sha256(api_key.encode()).hexdigest()


def _generate_api_key() -> str:
    """Generate a cryptographically secure API key."""
    return f"wb_{secrets.token_urlsafe(32)}"


def _slugify(text: str) -> str:
    """Convert text to a URL-safe slug."""
    import re
    slug = text.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


# ---------------------------------------------------------------------------
# TenantRepo
# ---------------------------------------------------------------------------

class TenantRepo:
    """CRUD operations for tenants.

    Tenants are the top-level isolation boundary. Each tenant has its own
    set of documents, pages, and query history.
    """

    def __init__(self, session: Session):
        self._session = session

    def create(
        self,
        name: str,
        slug: Optional[str] = None,
        settings: Optional[dict] = None,
    ) -> Tenant:
        """Create a new tenant with a generated API key.

        Args:
            name: Display name.
            slug: URL slug (auto-generated from name if omitted).
            settings: Optional tenant settings dict.

        Returns:
            Tenant model with the plaintext api_key (only available at creation).
        """
        slug = slug or _slugify(name)
        api_key = _generate_api_key()
        api_key_hash = _hash_api_key(api_key)

        row = TenantRow(
            id=uuid4(),
            name=name,
            slug=slug,
            api_key_hash=api_key_hash,
            settings=settings or {},
        )
        self._session.add(row)
        self._session.flush()

        return Tenant(
            id=row.id,
            name=row.name,
            slug=row.slug,
            api_key=api_key,  # Plaintext — only returned on creation
            settings=row.settings or {},
            created_at=row.created_at,
        )

    def get(self, tenant_id: UUID) -> Optional[Tenant]:
        """Get a tenant by ID."""
        row = self._session.query(TenantRow).filter_by(id=tenant_id).first()
        if row is None:
            return None
        return Tenant(
            id=row.id,
            name=row.name,
            slug=row.slug,
            settings=row.settings or {},
            created_at=row.created_at,
        )

    def get_by_slug(self, slug: str) -> Optional[Tenant]:
        """Get a tenant by slug."""
        row = self._session.query(TenantRow).filter_by(slug=slug).first()
        if row is None:
            return None
        return Tenant(
            id=row.id,
            name=row.name,
            slug=row.slug,
            settings=row.settings or {},
            created_at=row.created_at,
        )

    def authenticate(self, api_key: str) -> Optional[Tenant]:
        """Authenticate a tenant by API key.

        Args:
            api_key: Plaintext API key to verify.

        Returns:
            Tenant if found and active, None otherwise.
        """
        key_hash = _hash_api_key(api_key)
        row = (
            self._session.query(TenantRow)
            .filter_by(api_key_hash=key_hash, is_active=True)
            .first()
        )
        if row is None:
            return None
        return Tenant(
            id=row.id,
            name=row.name,
            slug=row.slug,
            settings=row.settings or {},
            created_at=row.created_at,
        )

    def update_settings(self, tenant_id: UUID, settings: dict) -> None:
        """Update a tenant's settings."""
        row = self._session.query(TenantRow).filter_by(id=tenant_id).first()
        if row:
            row.settings = {**(row.settings or {}), **settings}
            self._session.flush()

    def deactivate(self, tenant_id: UUID) -> None:
        """Deactivate a tenant (soft delete)."""
        row = self._session.query(TenantRow).filter_by(id=tenant_id).first()
        if row:
            row.is_active = False
            self._session.flush()

    def list_all(self, active_only: bool = True) -> list[Tenant]:
        """List all tenants."""
        query = self._session.query(TenantRow)
        if active_only:
            query = query.filter_by(is_active=True)
        rows = query.order_by(TenantRow.created_at.desc()).all()
        return [
            Tenant(
                id=r.id, name=r.name, slug=r.slug,
                settings=r.settings or {}, created_at=r.created_at,
            )
            for r in rows
        ]


# ---------------------------------------------------------------------------
# DocumentRepo
# ---------------------------------------------------------------------------

class DocumentRepo:
    """CRUD operations for documents, scoped to a tenant."""

    def __init__(self, session: Session, tenant_id: UUID):
        self._session = session
        self._tenant_id = tenant_id

    def create(
        self,
        filename: str,
        content_type: str,
        storage_key: str,
        size_bytes: int = 0,
        metadata: Optional[dict] = None,
    ) -> Document:
        """Create a new document record."""
        row = DocumentRow(
            id=uuid4(),
            tenant_id=self._tenant_id,
            filename=filename,
            content_type=content_type,
            storage_key=storage_key,
            size_bytes=size_bytes,
            metadata=metadata or {},
        )
        self._session.add(row)
        self._session.flush()
        return self._to_model(row)

    def get(self, document_id: UUID) -> Optional[Document]:
        """Get a document by ID."""
        row = (
            self._session.query(DocumentRow)
            .filter_by(id=document_id, tenant_id=self._tenant_id)
            .first()
        )
        return self._to_model(row) if row else None

    def update_status(
        self,
        document_id: UUID,
        status: DocumentStatus,
        parsed_text: Optional[str] = None,
    ) -> None:
        """Update a document's processing status."""
        row = (
            self._session.query(DocumentRow)
            .filter_by(id=document_id, tenant_id=self._tenant_id)
            .first()
        )
        if row:
            row.status = status.value
            if parsed_text is not None:
                row.parsed_text = parsed_text
            self._session.flush()

    def list_all(
        self,
        status: Optional[DocumentStatus] = None,
        limit: int = 50,
    ) -> list[Document]:
        """List documents, optionally filtered by status."""
        query = (
            self._session.query(DocumentRow)
            .filter_by(tenant_id=self._tenant_id)
        )
        if status:
            query = query.filter_by(status=status.value)
        rows = query.order_by(DocumentRow.created_at.desc()).limit(limit).all()
        return [self._to_model(r) for r in rows]

    def delete(self, document_id: UUID) -> bool:
        """Delete a document record. Returns True if found and deleted."""
        row = (
            self._session.query(DocumentRow)
            .filter_by(id=document_id, tenant_id=self._tenant_id)
            .first()
        )
        if row:
            self._session.delete(row)
            self._session.flush()
            return True
        return False

    @staticmethod
    def _to_model(row: DocumentRow) -> Document:
        return Document(
            id=row.id,
            tenant_id=row.tenant_id,
            filename=row.filename,
            content_type=row.content_type,
            storage_key=row.storage_key,
            status=DocumentStatus(row.status),
            parsed_text=row.parsed_text,
            metadata=row.metadata or {},
            size_bytes=row.size_bytes or 0,
            created_at=row.created_at,
        )


# ---------------------------------------------------------------------------
# PageRepo
# ---------------------------------------------------------------------------

class PageRepo:
    """CRUD operations for wiki pages, scoped to a tenant."""

    def __init__(self, session: Session, tenant_id: UUID):
        self._session = session
        self._tenant_id = tenant_id

    def create(
        self,
        title: str,
        slug: str,
        page_type: PageType,
        content: str,
        tags: Optional[list[str]] = None,
        sources: Optional[list[str]] = None,
        embedding: Optional[list[float]] = None,
    ) -> WikiPage:
        """Create a new wiki page."""
        row = WikiPageRow(
            id=uuid4(),
            tenant_id=self._tenant_id,
            title=title,
            slug=slug,
            type=page_type.value,
            content=content,
            tags=tags or [],
            sources=sources or [],
            embedding=embedding,
        )
        self._session.add(row)
        self._session.flush()
        return self._to_model(row)

    def get(self, page_id: UUID) -> Optional[WikiPage]:
        """Get a page by ID."""
        row = (
            self._session.query(WikiPageRow)
            .filter_by(id=page_id, tenant_id=self._tenant_id)
            .first()
        )
        return self._to_model(row) if row else None

    def get_by_slug(self, slug: str) -> Optional[WikiPage]:
        """Get a page by slug."""
        row = (
            self._session.query(WikiPageRow)
            .filter_by(slug=slug, tenant_id=self._tenant_id)
            .first()
        )
        return self._to_model(row) if row else None

    def get_by_title(self, title: str) -> Optional[WikiPage]:
        """Get a page by title (case-insensitive)."""
        row = (
            self._session.query(WikiPageRow)
            .filter(
                WikiPageRow.tenant_id == self._tenant_id,
                WikiPageRow.title.ilike(title),
            )
            .first()
        )
        return self._to_model(row) if row else None

    def update(
        self,
        page_id: UUID,
        content: Optional[str] = None,
        tags: Optional[list[str]] = None,
        sources: Optional[list[str]] = None,
        embedding: Optional[list[float]] = None,
    ) -> Optional[WikiPage]:
        """Update a wiki page's content and metadata."""
        row = (
            self._session.query(WikiPageRow)
            .filter_by(id=page_id, tenant_id=self._tenant_id)
            .first()
        )
        if row is None:
            return None

        if content is not None:
            row.content = content
        if tags is not None:
            row.tags = tags
        if sources is not None:
            row.sources = sources
        if embedding is not None:
            row.embedding = embedding
        row.updated_at = datetime.utcnow()

        self._session.flush()
        return self._to_model(row)

    def delete(self, page_id: UUID) -> bool:
        """Delete a wiki page."""
        row = (
            self._session.query(WikiPageRow)
            .filter_by(id=page_id, tenant_id=self._tenant_id)
            .first()
        )
        if row:
            self._session.delete(row)
            self._session.flush()
            return True
        return False

    def list_all(
        self,
        page_type: Optional[PageType] = None,
        limit: int = 100,
    ) -> list[WikiPage]:
        """List pages, optionally filtered by type."""
        query = (
            self._session.query(WikiPageRow)
            .filter_by(tenant_id=self._tenant_id)
        )
        if page_type:
            query = query.filter_by(type=page_type.value)
        rows = query.order_by(WikiPageRow.updated_at.desc()).limit(limit).all()
        return [self._to_model(r) for r in rows]

    def list_titles(self) -> list[str]:
        """Get all page titles for the tenant."""
        rows = (
            self._session.query(WikiPageRow.title)
            .filter_by(tenant_id=self._tenant_id)
            .order_by(WikiPageRow.title)
            .all()
        )
        return [r.title for r in rows]

    def list_summaries(self) -> list[dict[str, Any]]:
        """Get lightweight summaries of all pages (for LLM context)."""
        rows = (
            self._session.query(
                WikiPageRow.id,
                WikiPageRow.title,
                WikiPageRow.slug,
                WikiPageRow.type,
                WikiPageRow.tags,
            )
            .filter_by(tenant_id=self._tenant_id)
            .order_by(WikiPageRow.title)
            .all()
        )
        return [
            {
                "id": str(r.id),
                "title": r.title,
                "slug": r.slug,
                "type": r.type,
                "tags": list(r.tags or []),
            }
            for r in rows
        ]

    def search_by_tags(self, tags: list[str], limit: int = 20) -> list[WikiPage]:
        """Find pages matching any of the given tags."""
        rows = (
            self._session.query(WikiPageRow)
            .filter(
                WikiPageRow.tenant_id == self._tenant_id,
                WikiPageRow.tags.overlap(tags),
            )
            .order_by(WikiPageRow.updated_at.desc())
            .limit(limit)
            .all()
        )
        return [self._to_model(r) for r in rows]

    def count(self, page_type: Optional[PageType] = None) -> int:
        """Count pages, optionally by type."""
        query = (
            self._session.query(func.count(WikiPageRow.id))
            .filter_by(tenant_id=self._tenant_id)
        )
        if page_type:
            query = query.filter_by(type=page_type.value)
        return query.scalar() or 0

    @staticmethod
    def _to_model(row: WikiPageRow) -> WikiPage:
        return WikiPage(
            id=row.id,
            tenant_id=row.tenant_id,
            title=row.title,
            slug=row.slug,
            type=PageType(row.type),
            content=row.content,
            tags=list(row.tags or []),
            sources=list(row.sources or []),
            created_at=row.created_at,
            updated_at=row.updated_at,
        )


# ---------------------------------------------------------------------------
# JobRepo
# ---------------------------------------------------------------------------

class JobRepo:
    """CRUD operations for ingest jobs, scoped to a tenant."""

    def __init__(self, session: Session, tenant_id: UUID):
        self._session = session
        self._tenant_id = tenant_id

    def create(self, document_id: UUID) -> IngestJob:
        """Create a new ingest job."""
        row = IngestJobRow(
            id=uuid4(),
            tenant_id=self._tenant_id,
            document_id=document_id,
            status=JobStatus.QUEUED.value,
            created_at=datetime.utcnow(),
        )
        self._session.add(row)
        self._session.flush()
        return self._to_model(row)

    def get(self, job_id: UUID) -> Optional[IngestJob]:
        """Get a job by ID."""
        row = (
            self._session.query(IngestJobRow)
            .filter_by(id=job_id, tenant_id=self._tenant_id)
            .first()
        )
        return self._to_model(row) if row else None

    def update_status(
        self,
        job_id: UUID,
        status: JobStatus,
        progress: Optional[float] = None,
        error: Optional[str] = None,
    ) -> None:
        """Update a job's status and progress."""
        row = (
            self._session.query(IngestJobRow)
            .filter_by(id=job_id, tenant_id=self._tenant_id)
            .first()
        )
        if row:
            row.status = status.value
            if progress is not None:
                row.progress = progress
            if error is not None:
                row.error = error
            if status == JobStatus.ANALYZING and row.started_at is None:
                row.started_at = datetime.utcnow()
            self._session.flush()

    def complete(
        self,
        job_id: UUID,
        pages_created: int = 0,
        pages_updated: int = 0,
        links_added: int = 0,
    ) -> None:
        """Mark a job as completed with final stats."""
        row = (
            self._session.query(IngestJobRow)
            .filter_by(id=job_id, tenant_id=self._tenant_id)
            .first()
        )
        if row:
            row.status = JobStatus.COMPLETED.value
            row.progress = 1.0
            row.pages_created = pages_created
            row.pages_updated = pages_updated
            row.links_added = links_added
            row.completed_at = datetime.utcnow()
            self._session.flush()

    def fail(self, job_id: UUID, error: str) -> None:
        """Mark a job as failed."""
        row = (
            self._session.query(IngestJobRow)
            .filter_by(id=job_id, tenant_id=self._tenant_id)
            .first()
        )
        if row:
            row.status = JobStatus.FAILED.value
            row.error = error
            row.completed_at = datetime.utcnow()
            self._session.flush()

    def list_all(self, limit: int = 20) -> list[IngestJob]:
        """List recent jobs."""
        rows = (
            self._session.query(IngestJobRow)
            .filter_by(tenant_id=self._tenant_id)
            .order_by(IngestJobRow.created_at.desc())
            .limit(limit)
            .all()
        )
        return [self._to_model(r) for r in rows]

    @staticmethod
    def _to_model(row: IngestJobRow) -> IngestJob:
        return IngestJob(
            id=row.id,
            tenant_id=row.tenant_id,
            document_id=row.document_id,
            status=JobStatus(row.status),
            progress=row.progress or 0.0,
            pages_created=row.pages_created or 0,
            pages_updated=row.pages_updated or 0,
            links_added=row.links_added or 0,
            error=row.error,
            started_at=row.started_at,
            completed_at=row.completed_at,
            created_at=row.created_at,
        )


# ---------------------------------------------------------------------------
# QueryLogRepo
# ---------------------------------------------------------------------------

class QueryLogRepo:
    """Operations for query logging, scoped to a tenant."""

    def __init__(self, session: Session, tenant_id: UUID):
        self._session = session
        self._tenant_id = tenant_id

    def log(
        self,
        question: str,
        answer: str,
        tier: QueryTier,
        pages_consulted: Optional[list[str]] = None,
        model_used: Optional[str] = None,
        tokens_in: int = 0,
        tokens_out: int = 0,
        cost: float = 0.0,
    ) -> UUID:
        """Record a query and its result."""
        row = QueryLogRow(
            id=uuid4(),
            tenant_id=self._tenant_id,
            question=question,
            answer=answer,
            tier=tier.value,
            pages_consulted=pages_consulted or [],
            model_used=model_used,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost=cost,
        )
        self._session.add(row)
        self._session.flush()
        return row.id

    def list_recent(self, limit: int = 20) -> list[QueryLog]:
        """List recent queries."""
        rows = (
            self._session.query(QueryLogRow)
            .filter_by(tenant_id=self._tenant_id)
            .order_by(QueryLogRow.created_at.desc())
            .limit(limit)
            .all()
        )
        return [
            QueryLog(
                id=r.id,
                tenant_id=r.tenant_id,
                question=r.question,
                answer=r.answer,
                tier=QueryTier(r.tier),
                pages_consulted=list(r.pages_consulted or []),
                model_used=r.model_used,
                tokens_in=r.tokens_in or 0,
                tokens_out=r.tokens_out or 0,
                cost=r.cost or 0.0,
                created_at=r.created_at,
            )
            for r in rows
        ]


# ---------------------------------------------------------------------------
# CostRepo
# ---------------------------------------------------------------------------

class CostRepo:
    """Operations for cost record storage, scoped to a tenant."""

    def __init__(self, session: Session, tenant_id: UUID):
        self._session = session
        self._tenant_id = tenant_id

    def record(
        self,
        operation: str,
        model: str,
        tokens_in: int,
        tokens_out: int,
        cost: float,
    ) -> UUID:
        """Record a cost entry."""
        row = CostRecordRow(
            id=uuid4(),
            tenant_id=self._tenant_id,
            operation=operation,
            model=model,
            tokens_in=tokens_in,
            tokens_out=tokens_out,
            cost=cost,
        )
        self._session.add(row)
        self._session.flush()
        return row.id

    def sum_costs(
        self,
        period: str = "month",
        operation: Optional[str] = None,
    ) -> dict[str, Any]:
        """Sum costs for a period.

        Args:
            period: One of 'day', 'week', 'month', 'all'.
            operation: Optional filter by operation type.

        Returns:
            Dict with total_cost, total_tokens_in, total_tokens_out, and
            breakdown by model.
        """
        cutoff = self._period_cutoff(period)

        query = (
            self._session.query(
                CostRecordRow.model,
                func.sum(CostRecordRow.cost).label("total_cost"),
                func.sum(CostRecordRow.tokens_in).label("total_in"),
                func.sum(CostRecordRow.tokens_out).label("total_out"),
                func.count(CostRecordRow.id).label("call_count"),
            )
            .filter(CostRecordRow.tenant_id == self._tenant_id)
        )

        if cutoff:
            query = query.filter(CostRecordRow.created_at >= cutoff)
        if operation:
            query = query.filter(CostRecordRow.operation == operation)

        query = query.group_by(CostRecordRow.model)
        rows = query.all()

        breakdown = {}
        total_cost = 0.0
        total_in = 0
        total_out = 0

        for row in rows:
            model_cost = float(row.total_cost or 0)
            model_in = int(row.total_in or 0)
            model_out = int(row.total_out or 0)

            breakdown[row.model] = {
                "cost": model_cost,
                "tokens_in": model_in,
                "tokens_out": model_out,
                "calls": int(row.call_count or 0),
            }
            total_cost += model_cost
            total_in += model_in
            total_out += model_out

        return {
            "period": period,
            "total_cost": total_cost,
            "total_tokens_in": total_in,
            "total_tokens_out": total_out,
            "by_model": breakdown,
        }

    @staticmethod
    def _period_cutoff(period: str) -> Optional[datetime]:
        """Compute the cutoff datetime for a period."""
        now = datetime.utcnow()
        if period == "day":
            return now - timedelta(days=1)
        elif period == "week":
            return now - timedelta(weeks=1)
        elif period == "month":
            return now - timedelta(days=30)
        elif period == "all":
            return None
        else:
            return now - timedelta(days=30)
