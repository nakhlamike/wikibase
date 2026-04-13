"""Celery task definitions for WikiBase.

Each task receives primitive arguments (strings / ints) so they can be
safely serialized as JSON and dispatched across workers.
"""

from datetime import datetime

from celery import shared_task
from celery.utils.log import get_task_logger
from sqlalchemy import select

from wikibase.config import WikiBaseConfig
from wikibase.db.session import get_session, init_db
from wikibase.db.tables import (
    CostRecordRow,
    DocumentRow,
    IngestJobRow,
    WikiLinkRow,
    WikiPageRow,
)

logger = get_task_logger(__name__)


def _ensure_db():
    """Initialize the database connection if the worker hasn't done so yet."""
    try:
        from wikibase.db.session import get_engine
        get_engine()
    except RuntimeError:
        config = WikiBaseConfig()
        init_db(config)


# ---------------------------------------------------------------------------
# Ingest pipeline
# ---------------------------------------------------------------------------

@shared_task(bind=True, max_retries=3, default_retry_delay=30, queue="ingest")
def ingest_document(self, tenant_id: str, document_id: str):
    """Run the full ingest pipeline for a document.

    Steps:
    1. Parse the document (PDF, DOCX, HTML, etc.)
    2. Analyse the content with the LLM
    3. Generate / update wiki pages
    4. Build cross-references and wikilinks
    5. Record cost data

    On failure the job row is marked ``failed`` with the error message.
    """
    _ensure_db()
    config = WikiBaseConfig()

    with get_session() as session:
        # Look up the job row.
        job = (
            session.query(IngestJobRow)
            .filter_by(document_id=document_id, tenant_id=tenant_id)
            .order_by(IngestJobRow.created_at.desc())
            .first()
        )
        if job is None:
            logger.error("No ingest job found for document %s", document_id)
            return

        doc = session.query(DocumentRow).filter_by(id=document_id).first()
        if doc is None:
            job.status = "failed"
            job.error = "Document not found"
            return

        try:
            # -- Step 1: Parse -----------------------------------------------
            job.status = "parsing"
            job.progress = 0.1
            job.started_at = datetime.utcnow()
            session.flush()

            doc.status = "parsing"
            session.flush()

            # Import parser lazily -- heavy deps.
            from wikibase.parsers.base import get_parser
            parser = get_parser(doc.content_type)
            parse_result = parser.parse(doc.storage_key)

            doc.parsed_text = parse_result.text
            doc.status = "parsed"
            doc.metadata = {**(doc.metadata or {}), "word_count": parse_result.word_count}
            session.flush()

            # -- Step 2: Analyse with LLM ------------------------------------
            job.status = "analyzing"
            job.progress = 0.3
            session.flush()

            from wikibase.engine.ingest import analyse_document
            analysis = analyse_document(
                tenant_id=tenant_id,
                document=doc,
                parsed_text=parse_result.text,
                config=config,
            )

            # -- Step 3: Generate pages --------------------------------------
            job.status = "generating_pages"
            job.progress = 0.6
            session.flush()

            from wikibase.engine.ingest import generate_pages
            page_stats = generate_pages(
                tenant_id=tenant_id,
                document=doc,
                analysis=analysis,
                config=config,
                session=session,
            )

            job.pages_created = page_stats.get("created", 0)
            job.pages_updated = page_stats.get("updated", 0)
            session.flush()

            # -- Step 4: Cross-reference -------------------------------------
            job.status = "cross_referencing"
            job.progress = 0.85
            session.flush()

            from wikibase.engine.ingest import build_cross_references
            links_added = build_cross_references(
                tenant_id=tenant_id,
                session=session,
            )
            job.links_added = links_added

            # -- Done --------------------------------------------------------
            doc.status = "ingested"
            job.status = "completed"
            job.progress = 1.0
            job.completed_at = datetime.utcnow()

        except Exception as exc:
            logger.exception("Ingest failed for document %s: %s", document_id, exc)
            job.status = "failed"
            job.error = str(exc)[:2000]
            job.completed_at = datetime.utcnow()
            doc.status = "failed"

            # Retry transient errors.
            if self.request.retries < self.max_retries:
                raise self.retry(exc=exc)


# ---------------------------------------------------------------------------
# Lint
# ---------------------------------------------------------------------------

@shared_task(bind=True, queue="default")
def run_lint(self, tenant_id: str):
    """Run the wiki health check and persist the report.

    The report is stored as a JSON blob in the job result backend so
    callers can retrieve it via ``AsyncResult(task_id).result``.
    """
    _ensure_db()

    with get_session() as session:
        pages = (
            session.query(WikiPageRow)
            .filter_by(tenant_id=tenant_id)
            .all()
        )
        page_ids = {p.id for p in pages}

        issues: list[dict] = []

        # Orphan pages (no inbound links).
        linked_targets = set(
            r[0]
            for r in session.query(WikiLinkRow.target_page_id)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.target_page_id.isnot(None),
            )
            .all()
        )
        for p in pages:
            if p.id not in linked_targets and p.type != "source":
                issues.append({
                    "severity": "warning",
                    "category": "orphan",
                    "description": f"Page '{p.title}' has no inbound links",
                    "pages": [p.slug],
                })

        # Missing pages (dangling wikilinks).
        broken = (
            session.query(WikiLinkRow)
            .filter(
                WikiLinkRow.tenant_id == tenant_id,
                WikiLinkRow.target_page_id.is_(None),
            )
            .all()
        )
        seen: set[str] = set()
        for link in broken:
            if link.target_title not in seen:
                seen.add(link.target_title)
                issues.append({
                    "severity": "error",
                    "category": "missing_page",
                    "description": f"Wikilink target '{link.target_title}' has no page",
                    "pages": [],
                })

        # No outbound links.
        pages_with_out = set(
            r[0]
            for r in session.query(WikiLinkRow.source_page_id)
            .filter_by(tenant_id=tenant_id)
            .distinct()
            .all()
        )
        for p in pages:
            if p.id not in pages_with_out:
                issues.append({
                    "severity": "info",
                    "category": "weak_xref",
                    "description": f"Page '{p.title}' has no outbound links",
                    "pages": [p.slug],
                })

    return {
        "issues": issues,
        "total_issues": len(issues),
        "auto_fixable": sum(1 for i in issues if i["category"] == "missing_page"),
    }
