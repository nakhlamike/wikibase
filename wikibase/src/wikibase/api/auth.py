"""API-key authentication dependency."""

import hashlib

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select

from wikibase.db.session import get_session
from wikibase.db.tables import TenantRow

_bearer_scheme = HTTPBearer()


def _hash_key(raw_key: str) -> str:
    """Return the hex-encoded SHA-256 hash of an API key."""
    return hashlib.sha256(raw_key.encode()).hexdigest()


def get_tenant(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> TenantRow:
    """Extract the Bearer token, hash it, and look up the tenant.

    Returns the ``TenantRow`` ORM object so that downstream route handlers
    can use ``tenant.id`` for scoped queries.

    Raises:
        HTTPException 401 if the key is missing, invalid, or belongs to a
        deactivated tenant.
    """
    key_hash = _hash_key(credentials.credentials)

    with get_session() as session:
        stmt = select(TenantRow).where(
            TenantRow.api_key_hash == key_hash,
            TenantRow.is_active.is_(True),
        )
        tenant = session.execute(stmt).scalar_one_or_none()

        if tenant is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or inactive API key",
            )

        # Expunge so the object is usable outside the session.
        session.expunge(tenant)
        return tenant
