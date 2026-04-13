"""Query models."""

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class QueryTier(str, Enum):
    LOOKUP = "lookup"      # Direct wiki search, no LLM
    MEDIUM = "medium"      # Search + Haiku formats answer
    COMPLEX = "complex"    # Search + Sonnet synthesizes


class QueryResult(BaseModel):
    answer: str
    tier: QueryTier
    sources: list[dict] = Field(default_factory=list)  # [{title, slug, excerpt}]
    pages_consulted: int = 0
    model_used: Optional[str] = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost: float = 0.0
    cached: bool = False


class QueryLog(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    question: str
    answer: str
    tier: QueryTier
    pages_consulted: list[str] = Field(default_factory=list)
    model_used: Optional[str] = None
    tokens_in: int = 0
    tokens_out: int = 0
    cost: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"from_attributes": True}
