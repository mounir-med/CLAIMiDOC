"""Tests unitaires de l'endpoint /eval/summary."""
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.container import build_container
from app.core.permissions import Role
from app.main import create_app


def test_eval_summary_assure_forbidden():
    """GET /eval/summary interdit pour assuré."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("alice", "password12345678", Role.ASSURE)
    r = client.post("/auth/login", json={"username": "alice", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/eval/summary", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_eval_summary_gestionnaire_ok():
    """GET /eval/summary autorisé pour gestionnaire."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test",
                 eval_summary_path="nonexistent.json")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("gaspard", "password12345678", Role.GESTIONNAIRE)
    r = client.post("/auth/login", json={"username": "gaspard", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/eval/summary", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    data = r.json()
    # Fichier absent : fallback
    assert "note" in data or "metrics" in data


def test_eval_summary_superviseur_ok():
    """GET /eval/summary autorisé pour superviseur."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("sonia", "password12345678", Role.SUPERVISEUR)
    r = client.post("/auth/login", json={"username": "sonia", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/eval/summary", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
