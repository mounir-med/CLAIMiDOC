"""Composition des dépendances (injectées dans app.state ; remplaçables dans les tests)."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from qdrant_client import QdrantClient

from app.core.config import Settings
from app.core.db import Base, make_engine, make_session_factory
from app.core.rate_limit import RateLimiter
from app.core.storage import LocalStorage, MinioStorage, Storage
from app.core.users import UserStore
from app.ingestion.embed import make_embedder
from app.ingestion.pipeline import load_manifest
from app.rag.chain import RagService
from app.rag.llm import LLM, OpenAICompatLLM, StubLLM
from app.rag.reranker import make_reranker
from app.rag.retriever import QdrantRetriever


@dataclass
class Container:
    settings: Settings
    users: UserStore
    session_factory: Any
    rag: RagService
    limiter: RateLimiter
    storage: Storage
    doc_levels: dict[str, str]  # doc_id -> niveau_acces (depuis le manifest)
    vlm: Any = None
    workflow: Any = None
    mcp: Any = None
    extras: dict = field(default_factory=dict)


def make_llm(s: Settings) -> LLM:
    return OpenAICompatLLM(s.llm_base_url, s.llm_api_key, s.llm_model) if s.llm_mode == "openai" else StubLLM()


def build_container(s: Settings, qdrant: QdrantClient | None = None) -> Container:
    engine = make_engine(s.database_url)
    Base.metadata.create_all(engine)  # en prod : Alembic (voir backend/alembic)
    factory = make_session_factory(engine)
    embedder = make_embedder(s.embedder)
    retriever = QdrantRetriever(qdrant or QdrantClient(s.qdrant_url), s.qdrant_collection, embedder)
    rag = RagService(retriever, make_reranker(s.reranker, s.reranker_model), make_llm(s), min_score=s.rerank_min_score)
    storage: Storage = (
        MinioStorage(s.minio_endpoint, s.minio_access_key, s.minio_secret_key, s.minio_bucket)
        if s.storage_backend == "minio" else LocalStorage(s.corpus_dir)
    )
    manifest = Path(s.corpus_dir) / "manifest.json"
    entries = load_manifest(Path(s.corpus_dir)) if manifest.exists() else []
    c = Container(settings=s, users=UserStore(factory), session_factory=factory, rag=rag,
                  limiter=RateLimiter(s.rate_limit_per_minute), storage=storage,
                  doc_levels={f"{e['doc_id']}@{e['version']}": e["niveau_acces"] for e in entries})
    from app.mcp_client.client import InProcessGateway, McpHttpGateway
    from app.mcp_server.claims_store import ClaimsStore
    from app.vlm.client import make_vlm
    from app.workflow.graph import WorkflowDeps, WorkflowService, make_checkpointer

    c.vlm = make_vlm(s.vlm_mode, s.vlm_base_url, s.vlm_api_key, s.vlm_model)
    seed = json.loads(Path(s.mcp_claims_seed).read_text(encoding="utf-8")) if Path(s.mcp_claims_seed).exists() else {"policies": []}
    # MCP_URL vide => passerelle en processus (mêmes contrôles d'autorisation) ; sinon client MCP HTTP vers le serveur dédié
    c.mcp = McpHttpGateway(s.mcp_url) if s.mcp_url and s.app_env != "test" else InProcessGateway(ClaimsStore(s.mcp_db_path, s.mcp_claims_seed), s.approval_secret)
    refs = json.loads(Path(s.reference_prices).read_text(encoding="utf-8"))["parts"] if Path(s.reference_prices).exists() else {}
    c.workflow = WorkflowService(WorkflowDeps(gateway=c.mcp, retriever=retriever, ref_prices=refs,
                                              policies={p["policy_id"]: p["contract_doc_id"] for p in seed["policies"]},
                                              approval_secret=s.approval_secret, approval_ttl=s.approval_ttl_seconds),
                                 make_checkpointer(s.database_url))
    c.extras["manifest"] = {f"{e['doc_id']}@{e['version']}": e for e in entries}
    return c
