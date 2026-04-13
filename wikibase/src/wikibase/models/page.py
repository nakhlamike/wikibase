"""Wiki page models."""

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class PageType(str, Enum):
    SOURCE = "source"
    ENTITY = "entity"
    CONCEPT = "concept"
    ANALYSIS = "analysis"
    SYNTHESIS = "synthesis"


class WikiPage(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    title: str
    slug: str
    type: PageType
    content: str  # Markdown with [[wikilinks]]
    tags: list[str] = Field(default_factory=list)
    sources: list[str] = Field(default_factory=list)  # source document filenames
    embedding: Optional[list[float]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"from_attributes": True}


class PageVersion(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    page_id: UUID
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"from_attributes": True}


class WikiLink(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    source_page_id: UUID
    target_page_id: Optional[UUID] = None  # None if target doesn't exist yet
    target_title: str  # The [[wikilink]] text

    model_config = {"from_attributes": True}
