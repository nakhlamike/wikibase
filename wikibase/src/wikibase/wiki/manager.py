"""WikiManager — the top-level orchestrator for all wiki operations.

Coordinates the full ingest, query, lint, and search pipelines by wiring
together the LLM compiler, querier, wiki graph, linker, linter, and DB repos.
"""

from __future__ import annotations

import logging
import re
from datetime import datetime
from typing import Any, Optional
from uuid import UUID

from wikibase.config import WikiBaseConfig
from wikibase.costs.tracker import CostTracker
from wikibase.db.repos import DocumentRepo, JobRepo, PageRepo, QueryLogRepo
from wikibase.db.search import fulltext_search, hybrid_search, vector_search
from wikibase.db.session import get_session
from wikibase.db.tables import WikiPageRow
from wikibase.llm.client import LLMClient
from wikibase.llm.compiler import WikiCompiler
from wikibase.llm.querier import WikiQuerier
from wikibase.llm.schemas import GeneratedPage, PageTypeEnum
from wikibase.models.job import IngestJob, JobStatus
from wikibase.models.page import PageType, WikiPage
from wikibase.models.query import QueryResult, QueryTier
from wikibase.wiki.graph import WikiGraph
from wikibase.wiki.linker import AutoLinker
from wikibase.wiki.linter import LintReport, WikiLinter

logger = logging.getLogger(__name__)


def _slugify(title: str) -> str:
    """Convert a page title to a URL-safe slug."""
    slug = title.lower().strip()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"-+", "-", slug)
    return slug.strip("-")


# Mapping from schema enum to model enum
_PAGE_TYPE_MAP: dict[PageTypeEnum, PageType] = {
    PageTypeEnum.SOURCE: PageType.SOURCE,
    PageTypeEnum.ENTITY: PageType.ENTITY,
    PageTypeEnum.CONCEPT: PageType.CONCEPT,
    PageTypeEnum.ANALYSIS: PageType.ANALYSIS,
    PageTypeEnum.SYNTHESIS: PageType.SYNTHESIS,
}


class WikiManager:
    """Orchestrates all wiki operations: ingest, query, lint, search.

    This is the central coordination layer. It does NOT own the DB session
    lifecycle — it uses get_session() context managers for each operation
    to keep transactions scoped and clean.
    """

    def __init__(self, config: WikiBaseConfig):
        self._config = config
        self._llm = LLMClient(config)
        self._compiler = WikiCompiler(self._llm, config)
        self._querier = WikiQuerier(self._llm, config)
        self._linter = WikiLinter()
        self._cost_tracker = CostTracker(config)

    # ------------------------------------------------------------------
    # Ingest pipeline
    # ------------------------------------------------------------------

    async def ingest(
        self,
        tenant_id: UUID,
        document_id: UUID,
    ) -> IngestJob:
        """Run the full ingest pipeline for a document.

        Pipeline:
        1. Fetch document + parsed text from DB
        2. Analyze document with LLM (extract entities, concepts, claims)
        3. Generate wiki pages from analysis
        4. Save pages to DB
        5. Find and add cross-references
        6. Auto-link mentions across existing pages
        7. Update job record

        Args:
            tenant_id: Tenant UUID.
            document_id: Document UUID (must already be parsed).

        Returns:
            Completed IngestJob with stats.
        """
        with get_session() as session:
            doc_repo = DocumentRepo(session, tenant_id)
            job_repo = JobRepo(session, tenant_id)
            page_repo = PageRepo(session, tenant_id)

            # Fetch document
            doc = doc_repo.get(document_id)
            if doc is None:
                raise ValueError(f"Document {document_id} not found for tenant {tenant_id}")
            if not doc.parsed_text:
                raise ValueError(f"Document {document_id} has not been parsed yet")

            # Create job record
            job = job_repo.create(document_id=document_id)
            job_repo.update_status(job.id, JobStatus.ANALYZING, progress=0.1)

        # Phase 1: Analyze document (outside DB session — LLM call)
        analysis, analysis_usage = await self._compiler.analyze_document(
            parsed_text=doc.parsed_text,
            metadata={"filename": doc.filename, "content_type": doc.content_type},
        )
        self._cost_tracker.record(tenant_id, "ingest", analysis_usage)

        with get_session() as session:
            job_repo = JobRepo(session, tenant_id)
            job_repo.update_status(job.id, JobStatus.GENERATING_PAGES, progress=0.3)

            # Get existing pages for context
            page_repo = PageRepo(session, tenant_id)
            existing_pages = page_repo.list_summaries()

        # Phase 2: Generate pages (outside DB session — LLM call)
        generated_pages, gen_usage = await self._compiler.generate_pages(
            analysis=analysis,
            existing_pages=existing_pages,
            source_filename=doc.filename,
        )
        self._cost_tracker.record(tenant_id, "ingest", gen_usage)

        # Phase 3: Save pages to DB
        pages_created = 0
        pages_updated = 0
        new_page_titles: list[str] = []

        with get_session() as session:
            page_repo = PageRepo(session, tenant_id)

            for gen_page in generated_pages:
                page_type = _PAGE_TYPE_MAP.get(gen_page.page_type, PageType.SOURCE)
                slug = _slugify(gen_page.title)

                existing = page_repo.get_by_slug(slug)

                if existing and not gen_page.is_new:
                    # Update existing page
                    if gen_page.merge_strategy == "append":
                        new_content = existing.content + "\n\n" + gen_page.content
                    else:
                        new_content = gen_page.content

                    new_tags = list(set((existing.tags or []) + gen_page.tags))
                    new_sources = list(set((existing.sources or []) + gen_page.sources))

                    page_repo.update(
                        page_id=existing.id,
                        content=new_content,
                        tags=new_tags,
                        sources=new_sources,
                    )
                    pages_updated += 1
                else:
                    # Create new page
                    page_repo.create(
                        title=gen_page.title,
                        slug=slug,
                        page_type=page_type,
                        content=gen_page.content,
                        tags=gen_page.tags,
                        sources=gen_page.sources,
                    )
                    pages_created += 1
                    new_page_titles.append(gen_page.title)

            # Sync link graph for all new/updated pages
            all_pages = (
                session.query(WikiPageRow)
                .filter(WikiPageRow.tenant_id == tenant_id)
                .all()
            )
            for page_row in all_pages:
                WikiGraph.sync_links_for_page(session, tenant_id, page_row.id, page_row.content)

        # Phase 4: Cross-reference (outside DB session — LLM call)
        with get_session() as session:
            page_repo = PageRepo(session, tenant_id)
            updated_existing = page_repo.list_summaries()

        xref_suggestions, xref_usage = await self._compiler.find_cross_references(
            new_pages=generated_pages,
            existing_pages=updated_existing,
        )
        self._cost_tracker.record(tenant_id, "ingest", xref_usage)

        # Phase 5: Auto-link
        links_added = 0
        with get_session() as session:
            job_repo = JobRepo(session, tenant_id)
            job_repo.update_status(job.id, JobStatus.CROSS_REFERENCING, progress=0.8)

            links_added = AutoLinker.link_new_pages(session, tenant_id, new_page_titles)

        # Phase 6: Complete job
        with get_session() as session:
            job_repo = JobRepo(session, tenant_id)
            job_repo.complete(
                job_id=job.id,
                pages_created=pages_created,
                pages_updated=pages_updated,
                links_added=links_added,
            )

            # Reload final job state
            final_job = job_repo.get(job.id)

        logger.info(
            "Ingest complete for doc %s: %d pages created, %d updated, %d links added",
            document_id, pages_created, pages_updated, links_added,
        )
        return final_job

    # ------------------------------------------------------------------
    # Query pipeline
    # ------------------------------------------------------------------

    async def query(
        self,
        tenant_id: UUID,
        question: str,
    ) -> QueryResult:
        """Answer a question using the wiki knowledge base.

        Pipeline:
        1. Get all page titles
        2. Classify the query (tier + relevant pages)
        3. Fetch relevant pages
        4. Generate answer (or return page directly for lookup tier)
        5. Log the query

        Args:
            tenant_id: Tenant UUID.
            question: The user's question.

        Returns:
            QueryResult with answer, sources, and usage stats.
        """
        # Step 1: Get page titles
        with get_session() as session:
            page_repo = PageRepo(session, tenant_id)
            page_titles = page_repo.list_titles()

        if not page_titles:
            return QueryResult(
                answer="The wiki has no pages yet. Ingest some documents first.",
                tier=QueryTier.LOOKUP,
                pages_consulted=0,
            )

        # Step 2: Classify query
        analysis, classify_usage = await self._querier.classify_query(question, page_titles)
        self._cost_tracker.record(tenant_id, "query", classify_usage)

        tier = QueryTier(analysis.tier.value)

        # Step 3: Fetch relevant pages
        with get_session() as session:
            page_repo = PageRepo(session, tenant_id)

            relevant_pages: list[dict[str, Any]] = []
            for title in analysis.relevant_pages[:self._config.max_query_pages]:
                page = page_repo.get_by_title(title)
                if page:
                    relevant_pages.append({
                        "title": page.title,
                        "slug": page.slug,
                        "type": page.type,
                        "content": page.content,
                        "sources": list(page.sources or []),
                        "tags": list(page.tags or []),
                    })

            # Also run search queries if the classifier suggested them
            for sq in analysis.search_queries[:3]:
                search_results = fulltext_search(session, tenant_id, sq, limit=3)
                for sr in search_results:
                    if not any(rp["title"] == sr["title"] for rp in relevant_pages):
                        relevant_pages.append(sr)

        if not relevant_pages:
            return QueryResult(
                answer="I couldn't find any relevant pages in the wiki to answer this question.",
                tier=tier,
                pages_consulted=0,
                model_used=classify_usage.model,
                tokens_in=classify_usage.tokens_in,
                tokens_out=classify_usage.tokens_out,
                cost=classify_usage.cost,
            )

        # Step 4: Generate answer
        if tier == QueryTier.LOOKUP and len(relevant_pages) == 1:
            # Direct page return for simple lookups
            page = relevant_pages[0]
            result = self._querier.build_lookup_result(
                page_title=page["title"],
                page_content=page["content"],
                page_slug=page["slug"],
            )
        else:
            result, answer_usage = await self._querier.answer_query(
                question=question,
                relevant_pages=relevant_pages,
                tier=tier,
            )
            self._cost_tracker.record(tenant_id, "query", answer_usage)

        # Step 5: Log the query
        with get_session() as session:
            query_log_repo = QueryLogRepo(session, tenant_id)
            query_log_repo.log(
                question=question,
                answer=result.answer,
                tier=result.tier,
                pages_consulted=[p["title"] for p in relevant_pages],
                model_used=result.model_used,
                tokens_in=result.tokens_in,
                tokens_out=result.tokens_out,
                cost=result.cost,
            )

        return result

    # ------------------------------------------------------------------
    # Lint
    # ------------------------------------------------------------------

    async def lint(self, tenant_id: UUID) -> LintReport:
        """Run a full lint check on the tenant's wiki.

        Args:
            tenant_id: Tenant UUID.

        Returns:
            LintReport with all issues found.
        """
        with get_session() as session:
            report = self._linter.lint(session, tenant_id)
        return report

    async def lint_and_fix(self, tenant_id: UUID) -> dict[str, Any]:
        """Run lint and auto-fix what can be fixed.

        Returns:
            Dict with 'report' and 'fixed_count'.
        """
        with get_session() as session:
            report = self._linter.lint(session, tenant_id)
            fixed = self._linter.auto_fix(session, tenant_id, report)
        return {"report": report.to_dict(), "fixed_count": fixed}

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    async def search(
        self,
        tenant_id: UUID,
        query: str,
        limit: int = 10,
        embedding: Optional[list[float]] = None,
    ) -> list[WikiPage]:
        """Search wiki pages.

        Uses fulltext search by default. If an embedding vector is provided,
        uses hybrid search (combining fulltext + vector with RRF).

        Args:
            tenant_id: Tenant UUID.
            query: Search query string.
            limit: Max results.
            embedding: Optional query embedding for vector/hybrid search.

        Returns:
            List of matching WikiPage objects.
        """
        with get_session() as session:
            if embedding:
                results = hybrid_search(session, tenant_id, query, embedding, limit)
            else:
                results = fulltext_search(session, tenant_id, query, limit)

            pages = []
            for r in results:
                pages.append(WikiPage(
                    id=r["id"],
                    tenant_id=tenant_id,
                    title=r["title"],
                    slug=r["slug"],
                    type=PageType(r["type"]),
                    content=r["content"],
                    tags=r.get("tags", []),
                    sources=r.get("sources", []),
                ))

        return pages
