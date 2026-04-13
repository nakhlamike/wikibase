"""Document models."""

from datetime import datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class DocumentStatus(str, Enum):
    PENDING = "pending"
    PARSING = "parsing"
    PARSED = "parsed"
    INGESTING = "ingesting"
    INGESTED = "ingested"
    FAILED = "failed"


class Document(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    filename: str
    content_type: str
    storage_key: str
    status: DocumentStatus = DocumentStatus.PENDING
    parsed_text: Optional[str] = None
    metadata: dict = Field(default_factory=dict)
    size_bytes: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"from_attributes": True}


class ParseResult(BaseModel):
    """Output from a document parser."""
    text: str
    metadata: dict = Field(default_factory=dict)
    images: list[str] = Field(default_factory=list)  # storage keys for extracted images
    page_count: Optional[int] = None
    word_count: int = 0
