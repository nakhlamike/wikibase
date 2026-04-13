"""Local filesystem storage backend."""

from __future__ import annotations

import logging
import os
from pathlib import Path

from wikibase.storage.base import StorageError

logger = logging.getLogger(__name__)


class LocalStorage:
    """Stores blobs on the local filesystem.

    Keys are mapped to paths relative to a root directory. Forward slashes
    in keys become directory separators. Directories are created automatically.
    """

    def __init__(self, root_path: str):
        """Initialize local storage.

        Args:
            root_path: Root directory for all stored files. Created if it
                does not exist.
        """
        self._root = Path(root_path).resolve()
        self._root.mkdir(parents=True, exist_ok=True)
        logger.info("LocalStorage initialized at %s", self._root)

    def put(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        """Store data to a file.

        Args:
            key: Storage key (translated to a file path).
            data: Raw bytes to write.
            content_type: MIME type (stored in a sidecar .meta file).

        Returns:
            The storage key.
        """
        file_path = self._key_to_path(key)
        try:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            file_path.write_bytes(data)

            # Write metadata sidecar
            meta_path = file_path.with_suffix(file_path.suffix + ".meta")
            meta_path.write_text(content_type)

            logger.debug("LocalStorage.put: %s (%d bytes)", key, len(data))
            return key
        except OSError as e:
            raise StorageError(f"Failed to write {key}: {e}") from e

    def get(self, key: str) -> bytes:
        """Read a file's contents.

        Args:
            key: Storage key.

        Returns:
            Raw bytes.

        Raises:
            StorageError: If the file does not exist or cannot be read.
        """
        file_path = self._key_to_path(key)
        if not file_path.exists():
            raise StorageError(f"Key not found: {key}")
        try:
            return file_path.read_bytes()
        except OSError as e:
            raise StorageError(f"Failed to read {key}: {e}") from e

    def delete(self, key: str) -> bool:
        """Delete a file.

        Args:
            key: Storage key.

        Returns:
            True if deleted, False if it did not exist.
        """
        file_path = self._key_to_path(key)
        if not file_path.exists():
            return False
        try:
            file_path.unlink()
            # Also remove the metadata sidecar if it exists
            meta_path = file_path.with_suffix(file_path.suffix + ".meta")
            if meta_path.exists():
                meta_path.unlink()
            # Clean up empty parent directories
            self._cleanup_empty_dirs(file_path.parent)
            logger.debug("LocalStorage.delete: %s", key)
            return True
        except OSError as e:
            raise StorageError(f"Failed to delete {key}: {e}") from e

    def list(self, prefix: str = "") -> list[str]:
        """List all keys matching a prefix.

        Args:
            prefix: Key prefix to filter by.

        Returns:
            List of matching storage keys (without .meta files).
        """
        if prefix:
            search_dir = self._root / prefix.rstrip("/")
            if not search_dir.exists():
                # Prefix might be a partial path — search the parent
                search_dir = search_dir.parent
                if not search_dir.exists():
                    return []
        else:
            search_dir = self._root

        keys = []
        for file_path in search_dir.rglob("*"):
            if file_path.is_file() and not file_path.name.endswith(".meta"):
                key = str(file_path.relative_to(self._root))
                if key.startswith(prefix):
                    keys.append(key)

        return sorted(keys)

    def exists(self, key: str) -> bool:
        """Check if a file exists.

        Args:
            key: Storage key.

        Returns:
            True if the file exists.
        """
        return self._key_to_path(key).exists()

    def _key_to_path(self, key: str) -> Path:
        """Convert a storage key to an absolute file path.

        Validates that the resulting path is within the root directory
        to prevent path traversal attacks.
        """
        # Normalize the key — remove leading slashes and collapse ..
        clean_key = key.lstrip("/")
        file_path = (self._root / clean_key).resolve()

        # Security check: ensure the path is within our root
        if not str(file_path).startswith(str(self._root)):
            raise StorageError(f"Path traversal detected in key: {key}")

        return file_path

    def _cleanup_empty_dirs(self, dir_path: Path) -> None:
        """Remove empty parent directories up to the root."""
        while dir_path != self._root and dir_path.exists():
            try:
                if any(dir_path.iterdir()):
                    break  # Directory is not empty
                dir_path.rmdir()
                dir_path = dir_path.parent
            except OSError:
                break
