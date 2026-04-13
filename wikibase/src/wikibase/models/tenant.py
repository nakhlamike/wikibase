"""Tenant models."""

from datetime import datetime
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class TenantCreate(BaseModel):
    name: str
    slug: Optional[str] = None
    settings: dict = Field(default_factory=dict)


class Tenant(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str
    slug: str
    api_key: Optional[str] = None  # Only returned on creation
    settings: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"from_attributes": True}
