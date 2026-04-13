"""Tenant management routes."""

import hashlib
import re
import secrets
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status

from wikibase.api.auth import get_tenant
from wikibase.api.schemas import Envelope, TenantCreateRequest, TenantCreateResponse, TenantResponse
from wikibase.db.session import get_session
from wikibase.db.tables import TenantRow

router = APIRouter(prefix="/api/tenants", tags=["tenants"])


def _slugify(name: str) -> str:
    """Turn a tenant name into a URL-safe slug."""
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return slug or "tenant"


@router.post("", response_model=Envelope[TenantCreateResponse], status_code=201)
def create_tenant(body: TenantCreateRequest):
    """Create a new tenant.

    The raw API key is returned **once** in this response.  Store it
    securely -- it cannot be retrieved later.
    """
    raw_key = f"wb_{secrets.token_urlsafe(32)}"
    key_hash = hashlib.sha256(raw_key.encode()).hexdigest()
    slug = body.slug or _slugify(body.name)

    with get_session() as session:
        # Check slug uniqueness.
        existing = session.query(TenantRow).filter_by(slug=slug).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Tenant slug '{slug}' already exists",
            )

        row = TenantRow(
            id=uuid4(),
            name=body.name,
            slug=slug,
            api_key_hash=key_hash,
            settings=body.settings,
        )
        session.add(row)
        session.flush()

        result = TenantCreateResponse(
            id=row.id,
            name=row.name,
            slug=row.slug,
            api_key=raw_key,
            created_at=row.created_at,
        )

    return Envelope(data=result)


@router.get("/me", response_model=Envelope[TenantResponse])
def get_current_tenant(tenant: TenantRow = Depends(get_tenant)):
    """Return information about the currently-authenticated tenant."""
    return Envelope(
        data=TenantResponse(
            id=tenant.id,
            name=tenant.name,
            slug=tenant.slug,
            settings=tenant.settings or {},
            created_at=tenant.created_at,
        )
    )
