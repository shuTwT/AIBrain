from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "RAG Knowledge Base"
    app_env: str = "development"
    debug: bool = False
    secret_key: str = "change-me-in-production"

    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/rag_kb"
    redis_url: str = "redis://localhost:6379/0"

    chroma_host: str = "localhost"
    chroma_port: int = 8001

    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "rag-documents"

    oidc_issuer: str = ""
    oidc_client_id: str = ""
    oidc_client_secret: str = ""
    oidc_redirect_uri: str = ""

    openai_api_base: str = "https://api.openai.com/v1"
    openai_api_key: str = ""
    openai_model_name: str = "gpt-4"
    embedding_model_name: str = "text-embedding-3-small"

    default_chunk_size: int = 512
    default_chunk_overlap: int = 64
    default_top_k: int = 5
    default_score_threshold: float = 0.7
    default_temperature: float = 0.1

    celery_broker_url: str = "redis://localhost:6379/0"
    celery_result_backend: str = "redis://localhost:6379/0"

    max_file_size_mb: int = 100
    max_batch_upload_count: int = 20

    # Default admin user (auto-created on startup)
    default_admin_username: str = "admin"
    default_admin_password: str = "admin123"

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024


@lru_cache
def get_settings() -> Settings:
    return Settings()
