"""001 – initial schema

Revision ID: 001
Revises:
Create Date: 2026-04-07
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSON

# revision identifiers, used by Alembic.
revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # ------------------------------------------------------------------
    # pgvector extension
    # ------------------------------------------------------------------
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    # ------------------------------------------------------------------
    # tenants
    # ------------------------------------------------------------------
    op.create_table(
        "tenants",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(255), nullable=False, unique=True),
        sa.Column("api_key_hash", sa.String(128), nullable=False, unique=True),
        sa.Column("settings", JSON, server_default="{}"),
        sa.Column("is_active", sa.Boolean, server_default="true"),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("now()")),
    )

    # ------------------------------------------------------------------
    # documents
    # ------------------------------------------------------------------
    op.create_table(
        "documents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("filename", sa.String(512), nullable=False),
        sa.Column("content_type", sa.String(128), nullable=False),
        sa.Column("storage_key", sa.String(1024), nullable=False),
        sa.Column("status", sa.String(32), server_default="pending"),
        sa.Column("parsed_text", sa.Text, nullable=True),
        sa.Column("metadata", JSON, server_default="{}"),
        sa.Column("size_bytes", sa.Integer, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("now()")),
    )
    op.create_index("ix_documents_tenant_id", "documents", ["tenant_id"])
    op.create_index("ix_documents_tenant_status", "documents", ["tenant_id", "status"])

    # ------------------------------------------------------------------
    # wiki_pages
    # ------------------------------------------------------------------
    op.create_table(
        "wiki_pages",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(512), nullable=False),
        sa.Column("slug", sa.String(512), nullable=False),
        sa.Column("type", sa.String(32), nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("tags", ARRAY(sa.String), server_default="{}"),
        sa.Column("sources", ARRAY(sa.String), server_default="{}"),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime, server_default=sa.text("now()")),
    )

    # Add the vector column via raw SQL since Alembic doesn't have a
    # built-in type for pgvector.
    op.execute("ALTER TABLE wiki_pages ADD COLUMN embedding vector(1536)")

    op.create_index("ix_pages_tenant_id", "wiki_pages", ["tenant_id"])
    op.create_index("ix_pages_tenant_type", "wiki_pages", ["tenant_id", "type"])
    op.create_index("ix_pages_tags", "wiki_pages", ["tags"], postgresql_using="gin")
    op.create_unique_constraint("uq_page_tenant_slug", "wiki_pages", ["tenant_id", "slug"])

    # ------------------------------------------------------------------
    # wiki_page_versions
    # ------------------------------------------------------------------
    op.create_table(
        "wiki_page_versions",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "page_id",
            UUID(as_uuid=True),
            sa.ForeignKey("wiki_pages.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("now()")),
    )
    op.create_index("ix_page_versions_page_id", "wiki_page_versions", ["page_id"])

    # ------------------------------------------------------------------
    # wiki_links
    # ------------------------------------------------------------------
    op.create_table(
        "wiki_links",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "source_page_id",
            UUID(as_uuid=True),
            sa.ForeignKey("wiki_pages.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "target_page_id",
            UUID(as_uuid=True),
            sa.ForeignKey("wiki_pages.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("target_title", sa.String(512), nullable=False),
    )
    op.create_index("ix_links_tenant_id", "wiki_links", ["tenant_id"])
    op.create_index("ix_links_tenant_target", "wiki_links", ["tenant_id", "target_title"])
    op.create_index("ix_links_source", "wiki_links", ["source_page_id"])

    # ------------------------------------------------------------------
    # ingest_jobs
    # ------------------------------------------------------------------
    op.create_table(
        "ingest_jobs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "document_id",
            UUID(as_uuid=True),
            sa.ForeignKey("documents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(32), server_default="queued"),
        sa.Column("progress", sa.Float, server_default="0"),
        sa.Column("pages_created", sa.Integer, server_default="0"),
        sa.Column("pages_updated", sa.Integer, server_default="0"),
        sa.Column("links_added", sa.Integer, server_default="0"),
        sa.Column("error", sa.Text, nullable=True),
        sa.Column("started_at", sa.DateTime, nullable=True),
        sa.Column("completed_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("now()")),
    )
    op.create_index("ix_ingest_jobs_tenant_id", "ingest_jobs", ["tenant_id"])

    # ------------------------------------------------------------------
    # query_log
    # ------------------------------------------------------------------
    op.create_table(
        "query_log",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("question", sa.Text, nullable=False),
        sa.Column("answer", sa.Text, nullable=False),
        sa.Column("tier", sa.String(32), nullable=False),
        sa.Column("pages_consulted", ARRAY(sa.String), server_default="{}"),
        sa.Column("model_used", sa.String(64), nullable=True),
        sa.Column("tokens_in", sa.Integer, server_default="0"),
        sa.Column("tokens_out", sa.Integer, server_default="0"),
        sa.Column("cost", sa.Float, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("now()")),
    )
    op.create_index("ix_querylog_tenant_id", "query_log", ["tenant_id"])
    op.create_index("ix_querylog_tenant_date", "query_log", ["tenant_id", "created_at"])

    # ------------------------------------------------------------------
    # cost_records
    # ------------------------------------------------------------------
    op.create_table(
        "cost_records",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "tenant_id",
            UUID(as_uuid=True),
            sa.ForeignKey("tenants.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("operation", sa.String(32), nullable=False),
        sa.Column("model", sa.String(64), nullable=False),
        sa.Column("tokens_in", sa.Integer, server_default="0"),
        sa.Column("tokens_out", sa.Integer, server_default="0"),
        sa.Column("cost", sa.Float, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.text("now()")),
    )
    op.create_index("ix_costs_tenant_id", "cost_records", ["tenant_id"])
    op.create_index("ix_costs_tenant_date", "cost_records", ["tenant_id", "created_at"])


def downgrade() -> None:
    op.drop_table("cost_records")
    op.drop_table("query_log")
    op.drop_table("ingest_jobs")
    op.drop_table("wiki_links")
    op.drop_table("wiki_page_versions")
    op.drop_table("wiki_pages")
    op.drop_table("documents")
    op.drop_table("tenants")
    op.execute("DROP EXTENSION IF EXISTS vector")
