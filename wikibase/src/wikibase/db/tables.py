"""SQLAlchemy ORM models for the WikiBase database."""

import uuid
from datetime import datetime

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean, Column, DateTime, Enum, Float, ForeignKey, Index, Integer,
    String, Text, UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSON, UUID
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class TenantRow(Base):
    __tablename__ = "tenants"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False)
    slug = Column(String(255), nullable=False, unique=True)
    api_key_hash = Column(String(128), nullable=False, unique=True)
    settings = Column(JSON, default=dict)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    documents = relationship("DocumentRow", back_populates="tenant", cascade="all, delete-orphan")
    pages = relationship("WikiPageRow", back_populates="tenant", cascade="all, delete-orphan")


class DocumentRow(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    filename = Column(String(512), nullable=False)
    content_type = Column(String(128), nullable=False)
    storage_key = Column(String(1024), nullable=False)
    status = Column(String(32), default="pending")
    parsed_text = Column(Text, nullable=True)
    metadata = Column(JSON, default=dict)
    size_bytes = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    tenant = relationship("TenantRow", back_populates="documents")
    jobs = relationship("IngestJobRow", back_populates="document", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_documents_tenant_status", "tenant_id", "status"),
    )


class WikiPageRow(Base):
    __tablename__ = "wiki_pages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    title = Column(String(512), nullable=False)
    slug = Column(String(512), nullable=False)
    type = Column(String(32), nullable=False)  # source, entity, concept, analysis, synthesis
    content = Column(Text, nullable=False)
    tags = Column(ARRAY(String), default=list)
    sources = Column(ARRAY(String), default=list)
    embedding = Column(Vector(1536), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    tenant = relationship("TenantRow", back_populates="pages")
    versions = relationship("PageVersionRow", back_populates="page", cascade="all, delete-orphan")
    outbound_links = relationship(
        "WikiLinkRow", back_populates="source_page",
        foreign_keys="WikiLinkRow.source_page_id", cascade="all, delete-orphan",
    )

    __table_args__ = (
        UniqueConstraint("tenant_id", "slug", name="uq_page_tenant_slug"),
        Index("ix_pages_tenant_type", "tenant_id", "type"),
        Index("ix_pages_tags", "tags", postgresql_using="gin"),
    )


class PageVersionRow(Base):
    __tablename__ = "wiki_page_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    page_id = Column(UUID(as_uuid=True), ForeignKey("wiki_pages.id"), nullable=False, index=True)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    page = relationship("WikiPageRow", back_populates="versions")


class WikiLinkRow(Base):
    __tablename__ = "wiki_links"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    source_page_id = Column(UUID(as_uuid=True), ForeignKey("wiki_pages.id"), nullable=False)
    target_page_id = Column(UUID(as_uuid=True), ForeignKey("wiki_pages.id"), nullable=True)
    target_title = Column(String(512), nullable=False)

    source_page = relationship("WikiPageRow", foreign_keys=[source_page_id])
    target_page = relationship("WikiPageRow", foreign_keys=[target_page_id])

    __table_args__ = (
        Index("ix_links_tenant_target", "tenant_id", "target_title"),
        Index("ix_links_source", "source_page_id"),
    )


class IngestJobRow(Base):
    __tablename__ = "ingest_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    document_id = Column(UUID(as_uuid=True), ForeignKey("documents.id"), nullable=False)
    status = Column(String(32), default="queued")
    progress = Column(Float, default=0.0)
    pages_created = Column(Integer, default=0)
    pages_updated = Column(Integer, default=0)
    links_added = Column(Integer, default=0)
    error = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    document = relationship("DocumentRow", back_populates="jobs")


class QueryLogRow(Base):
    __tablename__ = "query_log"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    tier = Column(String(32), nullable=False)
    pages_consulted = Column(ARRAY(String), default=list)
    model_used = Column(String(64), nullable=True)
    tokens_in = Column(Integer, default=0)
    tokens_out = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_querylog_tenant_date", "tenant_id", "created_at"),
    )


class CostRecordRow(Base):
    __tablename__ = "cost_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False, index=True)
    operation = Column(String(32), nullable=False)  # ingest, query, lint, embed
    model = Column(String(64), nullable=False)
    tokens_in = Column(Integer, default=0)
    tokens_out = Column(Integer, default=0)
    cost = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_costs_tenant_date", "tenant_id", "created_at"),
    )
