"""Configuration for WikiBase."""

from enum import Enum
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class LLMBackend(str, Enum):
    API = "api"        # Anthropic API (paid per token)
    CLI = "cli"        # Claude Code CLI (uses Max subscription)


class StorageBackend(str, Enum):
    LOCAL = "local"
    S3 = "s3"


class LLMModel(str, Enum):
    HAIKU = "claude-haiku-4-5-20251001"
    SONNET = "claude-sonnet-4-6"
    OPUS = "claude-opus-4-6"


class WikiBaseConfig(BaseSettings):
    """Configuration — reads from environment variables or .env file."""

    model_config = {"env_prefix": "WIKIBASE_", "env_file": ".env"}

    # Database
    database_url: str = "postgresql://wikibase:wikibase@localhost:5432/wikibase"

    # LLM backend
    llm_backend: LLMBackend = LLMBackend.CLI  # Default to CLI (free with Max sub)
    anthropic_api_key: str = ""  # Only needed if llm_backend = "api"
    claude_cli_path: str = "claude"  # Path to claude CLI binary

    # LLM model selection
    ingest_model: LLMModel = LLMModel.SONNET
    query_model_simple: LLMModel = LLMModel.HAIKU
    query_model_complex: LLMModel = LLMModel.SONNET
    embedding_model: str = "voyage-3"

    # Storage
    storage_backend: StorageBackend = StorageBackend.LOCAL
    local_storage_path: str = "./data/storage"
    s3_bucket: str = ""
    s3_endpoint_url: Optional[str] = None  # For MinIO
    s3_access_key: str = ""
    s3_secret_key: str = ""
    s3_region: str = "us-east-1"

    # Redis (for Celery)
    redis_url: str = "redis://localhost:6379/0"

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # Limits
    max_document_size_mb: int = 50
    max_pages_per_ingest: int = 100
    max_query_pages: int = 15

    # Cost tracking
    cost_tracking_enabled: bool = True
