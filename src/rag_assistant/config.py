"""Settings, read from environment variables and an optional .env file."""

from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://rag:rag@localhost:5435/rag"
    db_schema: str = "public"

    llm_provider: Literal["ollama", "openai", "fake"] = "ollama"
    llm_model: str = "gemma3:12b"
    embedding_provider: Literal["ollama", "openai", "fake"] = "ollama"
    embedding_model: str = "bge-m3"
    # openai provider only: ask for shorter vectors. pgvector's HNSW index stops at 2000.
    embedding_dimensions: int | None = None
    # openai provider only: free tiers answer 429 often; the client backs off and retries.
    max_retries: int = 12
    ollama_base_url: str = "http://localhost:11434"
    openai_base_url: str | None = None
    openai_api_key: SecretStr | None = None

    chunk_size: int = 800
    chunk_overlap: int = 120
    top_k: int = 5
    candidate_k: int = 20
    rrf_k: int = 60
    # Weight of the keyword ranking in fusion; the vector ranking always weighs 1.
    keyword_weight: float = 1.0
    # Below this best cosine similarity the LLM is not called. Depends on the embedding model.
    min_similarity: float = 0.0
    max_upload_mb: int = 10
    # Host names the API answers to (blocks DNS rebinding against a local server).
    allowed_hosts: list[str] = ["localhost", "127.0.0.1"]
