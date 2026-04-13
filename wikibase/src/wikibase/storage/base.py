"""StorageBackend protocol — interface for file storage implementations."""

from __future__ import annotations

from typing import Protocol, runtime_checkable


@runtime_checkable
class StorageBackend(Protocol):
    """Protocol for blob storage backends.

    All implementations must support put, get, delete, and list operations.
    Storage keys are opaque strings that identify blobs within the backend.
    Keys may contain forward slashes to simulate a directory structure.
    """

    def put(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        """Store a blob.

        Args:
            key: Storage key (path-like, e.g., "tenants/abc/docs/file.pdf").
            data: Raw bytes to store.
            content_type: MIME type of the content.

        Returns:
            The storage key (same as input key, or a modified version if the
            backend adjusts it).

        Raises:
            StorageError: If the write fails.
        """
        ...

    def get(self, key: str) -> bytes:
        """Retrieve a blob by key.

        Args:
            key: Storage key.

        Returns:
            Raw bytes.

        Raises:
            StorageError: If the key does not exist or the read fails.
        """
        ...

    def delete(self, key: str) -> bool:
        """Delete a blob by key.

        Args:
            key: Storage key.

        Returns:
            True if the blob was deleted, False if it did not exist.

        Raises:
            StorageError: If the delete fails for reasons other than
            the blob not existing.
        """
        ...

    def list(self, prefix: str = "") -> list[str]:
        """List all keys matching a prefix.

        Args:
            prefix: Key prefix to filter by (e.g., "tenants/abc/").
                An empty string lists all keys.

        Returns:
            List of matching storage keys.
        """
        ...

    def exists(self, key: str) -> bool:
        """Check if a key exists in storage.

        Args:
            key: Storage key.

        Returns:
            True if the blob exists.
        """
        ...


class StorageError(Exception):
    """Raised when a storage operation fails."""
    pass
