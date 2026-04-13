"""Pydantic request / response models for the WikiBase REST API."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, Optional, TypeVar
from uuid import UUID

from pydantic import BaseModel, Field

T = TypeVar("T")


# ---------------------------------------------------------------------------
# Envelope
# ---------------------------------------------------------------------------

class Envelope(BaseModel, Generic[T]):
    """Standard API response wrapper."""
    data: T | None = None
    error: str | None = None


# ---------------------------------------------------------------------------
# Pagination
# ---------------------------------------------------------------------------

class PaginatedResponse(BaseModel, Generic[T]):
    """Paginated list wrapper."""
    items: list[T]
    total: int
    page: int
    per_page: int


# ---------------------------------------------------------------------------
# Tenants
# ---------------------------------------------------------------------------

class TenantCreateRequest(BaseModel):
    name: str
    slug: Optional[str] = None
    settings: dict[str, Any] = Field(default_factory=dict)


class TenantResponse(BaseModel):
    id: UUID
    name: str
    slug: str
    settings: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    model_config = {"from_attributes": True}


class TenantCreateResponse(BaseModel):
    """Returned once on creation -- includes the raw API key."""
    id: UUID
    name: str
    slug: str
    api_key: str
    created_at: datetime


# ---------------------------------------------------------------------------
# Documents
# ---------------------------------------------------------------------------

class UploadResponse(BaseModel):
    document_id: UUID
    job_id: UUID
    filename: str
    status: str


class DocumentResponse(BaseModel):
    id: UUID
    filename: str
    content_type: str
    status: str
    size_bytes: int
    metadata: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

class PageSummaryResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    type: str
    tags: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PageResponse(BaseModel):
    id: UUID
    title: str
    slug: str
    type: str
    content: str
    tags: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    outbound_links: list[str] = Field(default_factory=list)
    inbound_links: list[str] = Field(default_factory=list)

    model_config = {"from_attributes": True}


class PageVersionResponse(BaseModel):
    id: UUID
    page_id: UUID
    content: str
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Query
# ---------------------------------------------------------------------------

class QueryRequest(BaseModel):
    question: str
    max_sources: int = 10


class QueryResponse(BaseModel):
    answer: str
    tier: str
    sources: list[dict[str, Any]] = Field(default_factory=list)
    pages_consulted: int = 0
    model_used: Optional[str] = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost: float = 0.0
    cached: bool = False


class QueryLogResponse(BaseModel):
    id: UUID
    question: str
    answer: str
    tier: str
    pages_consulted: list[str] = Field(default_factory=list)
    model_used: Optional[str] = None
    cost: float = 0.0
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------

class SearchResultItem(BaseModel):
    slug: str
    title: str
    type: str
    excerpt: str
    tags: list[str] = Field(default_factory=list)
    score: float = 0.0


class TagCount(BaseModel):
    tag: str
    count: int


# ---------------------------------------------------------------------------
# Lint
# ---------------------------------------------------------------------------

class LintIssue(BaseModel):
    severity: str  # warning | error | info
    category: str  # contradiction | orphan | missing_page | stale | weak_xref | data_gap
    description: str
    pages: list[str] = Field(default_factory=list)


class LintReportResponse(BaseModel):
    issues: list[LintIssue] = Field(default_factory=list)
    total_issues: int = 0
    auto_fixable: int = 0
    created_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------

class JobResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    document_id: UUID
    status: str
    progress: float
    pages_created: int = 0
    pages_updated: int = 0
    links_added: int = 0
    error: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Costs
# ---------------------------------------------------------------------------

class CostSummary(BaseModel):
    total_cost: float
    total_tokens_in: int
    total_tokens_out: int
    period_start: datetime
    period_end: datetime


class CostBreakdownItem(BaseModel):
    operation: str
    model: str
    total_cost: float
    total_tokens_in: int
    total_tokens_out: int
    count: int


class StatsResponse(BaseModel):
    total_documents: int = 0
    total_pages: int = 0
    total_links: int = 0
    total_queries: int = 0
    pages_by_type: dict[str, int] = Field(default_factory=dict)
    recent_activity: list[dict[str, Any]] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Graph
# ---------------------------------------------------------------------------

class GraphNode(BaseModel):
    id: str
    title: str
    type: str
    slug: str


class GraphEdge(BaseModel):
    source: str
    target: str
    label: Optional[str] = None


class GraphResponse(BaseModel):
    nodes: list[GraphNode] = Field(default_factory=list)
    edges: list[GraphEdge] = Field(default_factory=list)
