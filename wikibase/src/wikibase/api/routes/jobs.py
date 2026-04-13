"""Job status routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import Envelope, JobResponse
from wikibase.db.session import get_session
from wikibase.db.tables import IngestJobRow, TenantRow

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


@router.get("/{job_id}", response_model=Envelope[JobResponse])
def get_job(job_id: UUID, tenant: TenantRow = Depends(get_tenant)):
    """Return the current status and progress of an ingest job."""
    with get_session() as session:
        row = (
            session.query(IngestJobRow)
            .filter_by(id=job_id, tenant_id=tenant.id)
            .first()
        )
        if row is None:
            raise HTTPException(status_code=404, detail="Job not found")

        return Envelope(
            data=JobResponse(
                id=row.id,
                tenant_id=row.tenant_id,
                document_id=row.document_id,
                status=row.status,
                progress=row.progress,
                pages_created=row.pages_created,
                pages_updated=row.pages_updated,
                links_added=row.links_added,
                error=row.error,
                started_at=row.started_at,
                completed_at=row.completed_at,
                created_at=row.created_at,
            )
        )
