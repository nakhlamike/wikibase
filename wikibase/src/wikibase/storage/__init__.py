"""Storage backend factory.

Provides create_storage() which reads the config and returns the appropriate
backend implementation.
"""

from __future__ import annotations

from wikibase.config import StorageBackend as StorageBackendEnum, WikiBaseConfig
from wikibase.storage.base import StorageBackend, StorageError
from wikibase.storage.local import LocalStorage
from wikibase.storage.s3 import S3Storage

__all__ = ["StorageBackend", "StorageError", "create_storage"]


def create_storage(config: WikiBaseConfig) -> StorageBackend:
    """Create a storage backend from configuration.

    Args:
        config: WikiBaseConfig instance.

    Returns:
        A StorageBackend implementation (LocalStorage or S3Storage).

    Raises:
        ValueError: If the configured backend is not recognized.
    """
    if config.storage_backend == StorageBackendEnum.LOCAL:
        return LocalStorage(root_path=config.local_storage_path)

    elif config.storage_backend == StorageBackendEnum.S3:
        if not config.s3_bucket:
            raise ValueError("S3 storage requires WIKIBASE_S3_BUCKET to be set")
        return S3Storage(
            bucket=config.s3_bucket,
            access_key=config.s3_access_key,
            secret_key=config.s3_secret_key,
            region=config.s3_region,
            endpoint_url=config.s3_endpoint_url,
        )

    else:
        raise ValueError(f"Unknown storage backend: {config.storage_backend}")
