"""Configuration par variables d'environnement. Aucun secret n'a de valeur par défaut."""
from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    jwt_secret: str = ""
    jwt_ttl_minutes: int = 60
    approval_secret: str = ""
    approval_ttl_seconds: int = 900
    escalation_threshold_eur: int = 2500
    bot_api_key: str = ""
    demo_users_password: str = ""
    rate_limit_per_minute: int = 30

    database_url: str = "sqlite+pysqlite:///./claimidoc.db"
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "claimidoc_v1"
    corpus_dir: str = "../data/corpus"
    storage_backend: str = "local"
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = ""
    minio_secret_key: str = ""
    minio_bucket: str = "claimidoc"

    embedder: str = "bge-m3"
    reranker: str = "none"
    reranker_model: str = "BAAI/bge-reranker-v2-m3"
    rerank_min_score: float = 0.0
    llm_mode: str = "stub"
    llm_base_url: str = "http://localhost:11434/v1"
    llm_api_key: str = ""
    llm_model: str = "qwen2.5:7b-instruct"
    vlm_mode: str = "stub"
    vlm_base_url: str = "http://localhost:8001/v1"
    vlm_api_key: str = ""
    vlm_model: str = "Qwen/Qwen2.5-VL-7B-Instruct"

    mcp_url: str = "http://localhost:8765/mcp"
    mcp_db_path: str = "./mcp_claims.sqlite3"
    reference_prices: str = "../data/reference/prix_pieces.json"
    mcp_claims_seed: str = "../data/claims_history/claims.json"
    eval_summary_path: str = "../docs/rapports/L4_5_resultats_observes.json"

    def require(self, name: str) -> str:
        value = getattr(self, name)
        if not value or len(value) < 16:
            raise RuntimeError(f"Variable d'environnement {name.upper()} manquante ou trop courte (>=16 car.)")
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()
