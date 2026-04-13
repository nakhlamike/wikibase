"""WikiBase — the main public API for the wikibase package.

This is the entry point for all operations. It initializes the database,
storage, and wiki manager, and exposes a clean synchronous interface that
wraps the async internals.

Usage::

    from wikibase import WikiBase, WikiBaseConfig

    config = WikiBaseConfig()  # reads from env / .env
    wb = WikiBase(config)

    tenant = wb.create_tenant("My Wiki")
    job = wb.ingest(tenant.id, file_path="/path/to/doc.pdf")
    result = wb.query(tenant.id, "What is X?")
"""

from __future__ import annotations

import asyncio
import logging
import mimetypes
from pathlib import Path
from typing import Any, Optional
from uuid import UUID

from wikibase.config import WikiBaseConfig
from wikibase.costs.tracker import CostTracker
from wikibase.db.repos import CostRepo, DocumentRepo, PageRepo, TenantRepo
from wikibase.db.session import get_session, init_db
from wikibase.models.document import Document, DocumentStatus
from wikibase.models.job import IngestJob
from wikibase.models.page import PageType, WikiPage
from wikibase.models.query import QueryResult
from wikibase.models.tenant import Tenant
from wikibase.storage import create_storage
from wikibase.storage.base import StorageBackend
from wikibase.wiki.manager import WikiManager

logger = logging.getLogger(__name__)


def _get_or_create_event_loop() -> asyncio.AbstractEventLoop:
    """Get the running event loop, or create a new one if none exists."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    return loop


def _run_async(coro):
    """Run an async coroutine from sync code, handling event loop edge cases."""
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None

    if loop and loop.is_running():
        # We're inside an existing event loop (e.g., Jupyter, FastAPI).
        # Create a new thread to run the coroutine.
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(asyncio.run, coro)
            return future.result()
    else:
        return asyncio.run(coro)


class WikiBase:
    """Main WikiBase client — the public API for all operations.

    Initializes the database, storage backend, and wiki manager on
    construction. All methods are synchronous; async internals are
    handled transparently.

    Args:
        config: WikiBaseConfig instance. If omitted, reads from
            environment variables / .env file.
    """

    def __init__(self, config: WikiBaseConfig | None = None):
        self._config = config or WikiBaseConfig()

        # Initialize database
        init_db(self._config)

        # Initialize storage backend
        self._storage: StorageBackend = create_storage(self._config)

        # Initialize wiki manager (owns LLM client, compiler, querier, etc.)
        self._manager = WikiManager(self._config)

        # Cost tracker
        self._cost_tracker = CostTracker(self._config)

        logger.info(
            "WikiBase initialized: storage=%s, ingest_model=%s",
            self._config.storage_backend.value,
            self._config.ingest_model.value,
        )

    # ------------------------------------------------------------------
    # Tenant management
    # ------------------------------------------------------------------

    def create_tenant(
        self,
        name: str,
        slug: str | None = None,
        settings: dict | None = None,
    ) -> Tenant:
        """Create a new tenant with an API key.

        Args:
            name: Display name for the tenant.
            slug: URL-safe identifier (auto-generated from name if omitted).
            settings: Optional tenant settings dict.

        Returns:
            Tenant model with the plaintext api_key (only available at creation).
        """
        with get_session() as session:
            repo = TenantRepo(session)
            tenant = repo.create(name=name, slug=slug, settings=settings)
        logger.info("Created tenant: %s (%s)", tenant.name, tenant.id)
        return tenant

    def get_tenant(self, tenant_id: UUID) -> Tenant | None:
        """Get a tenant by ID."""
        with get_session() as session:
            repo = TenantRepo(session)
            return repo.get(tenant_id)

    def authenticate_tenant(self, api_key: str) -> Tenant | None:
        """Authenticate a tenant by API key."""
        with get_session() as session:
            repo = TenantRepo(session)
            return repo.authenticate(api_key)

    # ------------------------------------------------------------------
    # Document ingest
    # ------------------------------------------------------------------

    def ingest(
        self,
        tenant_id: UUID,
        file_path: str | Path | None = None,
        file_bytes: bytes | None = None,
        filename: str | None = None,
        content_type: str | None = None,
    ) -> IngestJob:
        """Ingest a document into the wiki.

        Accepts either a file path or raw bytes. The document is stored,
        parsed, analyzed, and turned into wiki pages.

        Args:
            tenant_id: Tenant UUID.
            file_path: Path to a local file.
            file_bytes: Raw file bytes (alternative to file_path).
            filename: Original filename (required if using file_bytes).
            content_type: MIME type (auto-detected if omitted).

        Returns:
            IngestJob with results and stats.

        Raises:
            ValueError: If neither file_path nor file_bytes is provided,
                or if the file exceeds the size limit.
        """
        if file_path is None and file_bytes is None:
            raise ValueError("Either file_path or file_bytes must be provided")

        # Read file bytes and determine metadata
        if file_path is not None:
            path = Path(file_path)
            if not path.exists():
                raise ValueError(f"File not found: {file_path}")
            data = path.read_bytes()
            filename = filename or path.name
            content_type = content_type or mimetypes.guess_type(str(path))[0] or "application/octet-stream"
        else:
            data = file_bytes
            if not filename:
                raise ValueError("filename is required when using file_bytes")
            content_type = content_type or mimetypes.guess_type(filename)[0] or "application/octet-stream"

        # Check size limit
        max_bytes = self._config.max_document_size_mb * 1024 * 1024
        if len(data) > max_bytes:
            raise ValueError(
                f"File size ({len(data)} bytes) exceeds limit "
                f"({self._config.max_document_size_mb} MB)"
            )

        # Store the file
        storage_key = f"tenants/{tenant_id}/documents/{filename}"
        self._storage.put(storage_key, data, content_type)

        # Create document record
        with get_session() as session:
            doc_repo = DocumentRepo(session, tenant_id)
            doc = doc_repo.create(
                filename=filename,
                content_type=content_type,
                storage_key=storage_key,
                size_bytes=len(data),
            )
            document_id = doc.id

        # Parse the document
        parsed_text = self._parse_document(data, filename, content_type)

        with get_session() as session:
            doc_repo = DocumentRepo(session, tenant_id)
            doc_repo.update_status(
                document_id,
                DocumentStatus.PARSED,
                parsed_text=parsed_text,
            )

        # Run the full ingest pipeline (async)
        job = _run_async(self._manager.ingest(tenant_id, document_id))

        return job

    def _parse_document(self, data: bytes, filename: str, content_type: str) -> str:
        """Parse a document into plain text.

        Delegates to the appropriate parser based on content type.
        Falls back to UTF-8 text decoding for unknown types.

        Args:
            data: Raw file bytes.
            filename: Original filename.
            content_type: MIME type.

        Returns:
            Extracted plain text.
        """
        from wikibase.parsers.base import Parser

        # Try to find a registered parser
        # For now, handle common types inline
        lower_name = filename.lower()

        if lower_name.endswith(".md") or lower_name.endswith(".txt"):
            return data.decode("utf-8", errors="replace")

        if lower_name.endswith(".html") or lower_name.endswith(".htm"):
            return self._strip_html(data.decode("utf-8", errors="replace"))

        # Default: try to decode as text
        try:
            return data.decode("utf-8")
        except UnicodeDecodeError:
            return data.decode("latin-1", errors="replace")

    @staticmethod
    def _strip_html(html: str) -> str:
        """Crude HTML to text conversion for basic cases."""
        import re
        # Remove script and style elements
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.DOTALL | re.IGNORECASE)
        # Remove HTML tags
        text = re.sub(r"<[^>]+>", " ", text)
        # Collapse whitespace
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    # ------------------------------------------------------------------
    # Query
    # ------------------------------------------------------------------

    def query(self, tenant_id: UUID, question: str) -> QueryResult:
        """Ask a question and get an answer synthesized from the wiki.

        Args:
            tenant_id: Tenant UUID.
            question: The question to answer.

        Returns:
            QueryResult with answer, sources, and usage stats.
        """
        return _run_async(self._manager.query(tenant_id, question))

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(
        self,
        tenant_id: UUID,
        query: str,
        limit: int = 10,
    ) -> list[WikiPage]:
        """Search wiki pages by text.

        Args:
            tenant_id: Tenant UUID.
            query: Search query string.
            limit: Maximum number of results.

        Returns:
            List of matching WikiPage objects.
        """
        return _run_async(self._manager.search(tenant_id, query, limit))

    # ------------------------------------------------------------------
    # Lint
    # ------------------------------------------------------------------

    def lint(self, tenant_id: UUID) -> dict:
        """Run a health check on the wiki.

        Args:
            tenant_id: Tenant UUID.

        Returns:
            Lint report as a dict with issues, stats, and fix counts.
        """
        report = _run_async(self._manager.lint(tenant_id))
        return report.to_dict()

    # ------------------------------------------------------------------
    # Page management
    # ------------------------------------------------------------------

    def get_pages(
        self,
        tenant_id: UUID,
        page_type: str | PageType | None = None,
        limit: int = 100,
    ) -> list[WikiPage]:
        """List wiki pages, optionally filtered by type.

        Args:
            tenant_id: Tenant UUID.
            page_type: Filter by type (e.g., "source", "entity", "concept").
            limit: Maximum pages to return.

        Returns:
            List of WikiPage objects.
        """
        pt = None
        if page_type is not None:
            pt = PageType(page_type) if isinstance(page_type, str) else page_type

        with get_session() as session:
            repo = PageRepo(session, tenant_id)
            return repo.list_all(page_type=pt, limit=limit)

    def get_page(self, tenant_id: UUID, slug: str) -> WikiPage | None:
        """Get a single wiki page by slug.

        Args:
            tenant_id: Tenant UUID.
            slug: Page URL slug.

        Returns:
            WikiPage or None if not found.
        """
        with get_session() as session:
            repo = PageRepo(session, tenant_id)
            return repo.get_by_slug(slug)

    # ------------------------------------------------------------------
    # Costs
    # ------------------------------------------------------------------

    def get_costs(
        self,
        tenant_id: UUID,
        period: str = "month",
    ) -> dict:
        """Get aggregated LLM costs for a tenant.

        Args:
            tenant_id: Tenant UUID.
            period: Time period — 'day', 'week', 'month', or 'all'.

        Returns:
            Dict with total_cost, token counts, and per-model breakdown.
        """
        return self._cost_tracker.get_costs(tenant_id, period=period)

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------

    def get_graph(self, tenant_id: UUID) -> dict:
        """Get the full link graph for visualization.

        Args:
            tenant_id: Tenant UUID.

        Returns:
            Dict with 'nodes' and 'edges' lists.
        """
        from wikibase.wiki.graph import WikiGraph

        with get_session() as session:
            return WikiGraph.build_full_graph(session, tenant_id)
