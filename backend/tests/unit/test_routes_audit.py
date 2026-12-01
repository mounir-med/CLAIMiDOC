"""Tests unitaires de l'endpoint /admin/audit."""
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.container import build_container
from app.core.permissions import Role
from app.main import create_app


def test_admin_audit_assure_forbidden():
    """GET /admin/audit interdit pour assuré."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("alice", "password12345678", Role.ASSURE)
    r = client.post("/auth/login", json={"username": "alice", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/admin/audit", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_admin_audit_gestionnaire_forbidden():
    """GET /admin/audit interdit pour gestionnaire."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("gaspard", "password12345678", Role.GESTIONNAIRE)
    r = client.post("/auth/login", json={"username": "gaspard", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/admin/audit", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 403


def test_admin_audit_superviseur_ok():
    """GET /admin/audit autorisé pour superviseur."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("sonia", "password12345678", Role.SUPERVISEUR)
    r = client.post("/auth/login", json={"username": "sonia", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/admin/audit", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    audit = r.json()
    assert isinstance(audit, list)
    # Au moins l'événement login
    assert len(audit) >= 1
    assert any(e["action"] == "login" for e in audit)


def test_admin_audit_no_sensitive_data():
    """GET /admin/audit ne renvoie jamais de données sensibles."""
    s = Settings(app_env="test", jwt_secret="test_secret_1234567890", demo_users_password="test")
    c = build_container(s)
    client = TestClient(create_app(c))

    c.users.create_user("sonia", "password12345678", Role.SUPERVISEUR)
    r = client.post("/auth/login", json={"username": "sonia", "password": "password12345678"})
    token = r.json()["access_token"]

    r = client.get("/admin/audit", headers={"Authorization": f"Bearer {token}"})
    audit = r.json()
    for event in audit:
        # Vérifier qu'il n'y a que des métadonnées
        assert "user_id" in event
        assert "action" in event
        assert "ts" in event
        assert "outcome" in event
        # Pas de contenu sensible (password, token, etc.)
        assert "password" not in str(event).lower()
        assert "token" not in str(event).lower()
