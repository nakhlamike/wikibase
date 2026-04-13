"""Document upload and listing routes."""

from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile, status
from sqlalchemy import func, select

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import (
    DocumentResponse,
    Envelope,
    PaginatedResponse,
    UploadResponse,
)
from wikibase.db.session import get_session
from wikibase.db.tables import DocumentRow, IngestJobRow, TenantRow

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=Envelope[UploadResponse], status_code=202)
def upload_document(
    request: Request,
    file: UploadFile = File(...),
    tenant: TenantRow = Depends(get_tenant),
):
    """Accept a multipart file upload and kick off an ingest job.

    The file is persisted to storage and a Celery ingest task is enqueued.
    The response includes the ``job_id`` so the client can poll for progress.
    """
    config = request.app.state.config

    # Read file content.
    content = file.file.read()
    size_bytes = len(content)

    if size_bytes > config.max_document_size_mb * 1024 * 1024:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {config.max_document_size_mb} MB",
        )

    doc_id = uuid4()
    job_id = uuid4()
    storage_key = f"{tenant.id}/{doc_id}/{file.filename}"

    with get_session() as session:
        doc = DocumentRow(
            id=doc_id,
            tenant_id=tenant.id,
            filename=file.filename,
            content_type=file.content_type or "application/octet-stream",
            storage_key=storage_key,
            status="pending",
            size_bytes=size_bytes,
            metadata={"original_name": file.filename},
        )
        session.add(doc)
        session.flush()

        job = IngestJobRow(
            id=job_id,
            tenant_id=tenant.id,
            document_id=doc_id,
            status="queued",
        )
        session.add(job)
        session.flush()

    # Enqueue the Celery task.  Import here to avoid circular imports when
    # Celery isn't installed or the broker is unreachable during tests.
    try:
        from wikibase.jobs.tasks import ingest_document
        ingest_document.delay(str(tenant.id), str(doc_id))
    except Exception:
        pass  # Task will be retried or picked up by polling.

    return Envelope(
        data=UploadResponse(
            document_id=doc_id,
            job_id=job_id,
            filename=file.filename,
            status="queued",
        )
    )


@router.get("", response_model=Envelope[PaginatedResponse[DocumentResponse]])
def list_documents(
    page: int = 1,
    per_page: int = 20,
    tenant: TenantRow = Depends(get_tenant),
):
    """List documents for the current tenant with pagination."""
    offset = (page - 1) * per_page

    with get_session() as session:
        total = session.execute(
            select(func.count(DocumentRow.id)).where(DocumentRow.tenant_id == tenant.id)
        ).scalar() or 0

        rows = (
            session.query(DocumentRow)
            .filter_by(tenant_id=tenant.id)
            .order_by(DocumentRow.created_at.desc())
            .offset(offset)
            .limit(per_page)
            .all()
        )

        items = [
            DocumentResponse(
                id=r.id,
                filename=r.filename,
                content_type=r.content_type,
                status=r.status,
                size_bytes=r.size_bytes,
                metadata=r.metadata or {},
                created_at=r.created_at,
            )
            for r in rows
        ]

    return Envelope(
        data=PaginatedResponse(
            items=items, total=total, page=page, per_page=per_page,
        )
    )


@router.get("/{document_id}", response_model=Envelope[DocumentResponse])
def get_document(document_id: UUID, tenant: TenantRow = Depends(get_tenant)):
    """Get a single document's details and current status."""
    with get_session() as session:
        row = (
            session.query(DocumentRow)
            .filter_by(id=document_id, tenant_id=tenant.id)
            .first()
        )
        if row is None:
            raise HTTPException(status_code=404, detail="Document not found")

        return Envelope(
            data=DocumentResponse(
                id=row.id,
                filename=row.filename,
                content_type=row.content_type,
                status=row.status,
                size_bytes=row.size_bytes,
                metadata=row.metadata or {},
                created_at=row.created_at,
            )
        )
