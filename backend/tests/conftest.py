from __future__ import annotations

import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("APP_ENV", "test")
os.environ["JWT_SECRET"] = "test-jwt-secret-0123456789abcdef"
os.environ["APPROVAL_SECRET"] = "test-approval-secret-0123456789ab"
os.environ["BOT_API_KEY"] = "test-bot-key-0123456789abcdef"
os.environ["DEMO_USERS_PASSWORD"] = "demo-password-for-tests"
os.environ["DATABASE_URL"] = "sqlite+pysqlite://"
os.environ["EMBEDDER"] = "hash"
os.environ["RERANKER"] = "lexical"
os.environ["RERANK_MIN_SCORE"] = "0.5"
os.environ["CORPUS_DIR"] = str(ROOT / "data" / "corpus")
os.environ["REFERENCE_PRICES"] = str(ROOT / "data" / "reference" / "prix_pieces.json")

from app.core.config import Settings  # noqa: E402
from app.core.container import build_container  # noqa: E402
from app.core.permissions import Role  # noqa: E402
from app.ingestion.embed import HashEmbedder  # noqa: E402
from app.ingestion.index_qdrant import ensure_collection, upsert_chunks  # noqa: E402
from app.ingestion.pipeline import build_all_records  # noqa: E402
from app.main import create_app  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from qdrant_client import QdrantClient  # noqa: E402

PASSWORD = "demo-password-for-tests"


@pytest.fixture(scope="session")
def settings() -> Settings:
    return Settings()


@pytest.fixture(scope="session")
def records():
    return build_all_records(ROOT / "data" / "corpus", ocr=True)


@pytest.fixture(scope="session")
def qdrant(settings, records):
    client = QdrantClient(":memory:")
    emb = HashEmbedder()
    ensure_collection(client, settings.qdrant_collection, emb.dim)
    upsert_chunks(client, settings.qdrant_collection, records, emb)
    return client


@pytest.fixture()
def container(settings, qdrant):
    c = build_container(settings, qdrant=qdrant)
    for name, role in (("alice", Role.ASSURE), ("gaspard", Role.GESTIONNAIRE), ("sonia", Role.SUPERVISEUR)):
        c.users.create_user(name, PASSWORD, role)
    return c


@pytest.fixture()
def client(container):
    return TestClient(create_app(container))


def login(client: TestClient, username: str) -> dict:
    r = client.post("/auth/login", json={"username": username, "password": PASSWORD})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture()
def h_assure(client):
    return login(client, "alice")


@pytest.fixture()
def h_gest(client):
    return login(client, "gaspard")


@pytest.fixture()
def h_sup(client):
    return login(client, "sonia")
