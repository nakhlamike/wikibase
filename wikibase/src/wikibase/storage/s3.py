"""S3/MinIO storage backend using boto3."""

from __future__ import annotations

import logging

import boto3
from botocore.exceptions import ClientError

from wikibase.storage.base import StorageError

logger = logging.getLogger(__name__)


class S3Storage:
    """Stores blobs in an S3-compatible bucket (AWS S3 or MinIO).

    Keys map directly to S3 object keys within the configured bucket.
    """

    def __init__(
        self,
        bucket: str,
        access_key: str,
        secret_key: str,
        region: str = "us-east-1",
        endpoint_url: str | None = None,
    ):
        """Initialize S3 storage.

        Args:
            bucket: S3 bucket name.
            access_key: AWS access key ID.
            secret_key: AWS secret access key.
            region: AWS region (default: us-east-1).
            endpoint_url: Custom endpoint URL for S3-compatible services
                like MinIO (e.g., "http://localhost:9000").
        """
        self._bucket = bucket

        session = boto3.Session(
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name=region,
        )

        client_kwargs: dict = {}
        if endpoint_url:
            client_kwargs["endpoint_url"] = endpoint_url

        self._client = session.client("s3", **client_kwargs)
        self._resource = session.resource("s3", **client_kwargs)

        # Ensure bucket exists (useful for MinIO/dev environments)
        self._ensure_bucket()
        logger.info("S3Storage initialized: bucket=%s, endpoint=%s", bucket, endpoint_url or "AWS")

    def put(self, key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
        """Upload a blob to S3.

        Args:
            key: S3 object key.
            data: Raw bytes to upload.
            content_type: MIME type for the Content-Type header.

        Returns:
            The storage key.
        """
        try:
            self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=data,
                ContentType=content_type,
            )
            logger.debug("S3Storage.put: %s (%d bytes)", key, len(data))
            return key
        except ClientError as e:
            raise StorageError(f"S3 put failed for {key}: {e}") from e

    def get(self, key: str) -> bytes:
        """Download a blob from S3.

        Args:
            key: S3 object key.

        Returns:
            Raw bytes.

        Raises:
            StorageError: If the key does not exist or download fails.
        """
        try:
            response = self._client.get_object(Bucket=self._bucket, Key=key)
            return response["Body"].read()
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code in ("NoSuchKey", "404"):
                raise StorageError(f"Key not found in S3: {key}") from e
            raise StorageError(f"S3 get failed for {key}: {e}") from e

    def delete(self, key: str) -> bool:
        """Delete a blob from S3.

        Args:
            key: S3 object key.

        Returns:
            True if the object was deleted. S3 does not error on deleting
            non-existent keys, so this checks existence first.
        """
        if not self.exists(key):
            return False
        try:
            self._client.delete_object(Bucket=self._bucket, Key=key)
            logger.debug("S3Storage.delete: %s", key)
            return True
        except ClientError as e:
            raise StorageError(f"S3 delete failed for {key}: {e}") from e

    def list(self, prefix: str = "") -> list[str]:
        """List all object keys matching a prefix.

        Handles pagination for large result sets.

        Args:
            prefix: Key prefix to filter by.

        Returns:
            List of matching S3 object keys.
        """
        keys: list[str] = []
        try:
            paginator = self._client.get_paginator("list_objects_v2")
            page_iterator = paginator.paginate(
                Bucket=self._bucket,
                Prefix=prefix,
            )

            for page in page_iterator:
                for obj in page.get("Contents", []):
                    keys.append(obj["Key"])

        except ClientError as e:
            raise StorageError(f"S3 list failed for prefix '{prefix}': {e}") from e

        return keys

    def exists(self, key: str) -> bool:
        """Check if an object exists in S3.

        Args:
            key: S3 object key.

        Returns:
            True if the object exists.
        """
        try:
            self._client.head_object(Bucket=self._bucket, Key=key)
            return True
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code in ("404", "NoSuchKey"):
                return False
            raise StorageError(f"S3 exists check failed for {key}: {e}") from e

    def _ensure_bucket(self) -> None:
        """Create the bucket if it does not exist.

        Useful for development with MinIO. In production, buckets should
        be pre-created with proper policies.
        """
        try:
            self._client.head_bucket(Bucket=self._bucket)
        except ClientError as e:
            error_code = e.response.get("Error", {}).get("Code", "")
            if error_code in ("404", "NoSuchBucket"):
                try:
                    self._client.create_bucket(
                        Bucket=self._bucket,
                        CreateBucketConfiguration={
                            "LocationConstraint": self._client.meta.region_name,
                        },
                    )
                    logger.info("Created S3 bucket: %s", self._bucket)
                except ClientError as create_error:
                    logger.warning("Could not create bucket %s: %s", self._bucket, create_error)
            else:
                logger.warning("Could not check bucket %s: %s", self._bucket, e)
